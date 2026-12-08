# backend/utils/auth.py
"""
Autenticacao simples por token assinado (nao-JWT, usa itsdangerous que ja
vem junto com o Flask -- sem dependencia nova). Um usuario so por enquanto,
sem checagem de papel/permissao: token valido = pode usar a API.
"""
import secrets

from flask import g, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

from config import Config
from extensions import db
from utils.api_response import error_response

TOKEN_MAX_AGE_SECONDS = 60 * 60 * 24 * 7

COOKIE_NAME = 'hub_token'
CSRF_COOKIE_NAME = 'hub_csrf'
# Cookie separado do de sessão -- só existe pra platform admin que "entrou"
# numa empresa (ver routes/platform_routes.py). Guarda so o empresa_id
# escolhido, nunca é lido/confiado por si só: o middleware sempre confere
# de novo que o dono do cookie é is_platform_admin antes de usar o valor.
VIEW_COOKIE_NAME = 'hub_platform_view'
_SAFE_METHODS = {'GET', 'HEAD', 'OPTIONS'}
_PASSWORD_CHANGE_SAFE_PATHS = {
    '/api/v1/auth/me',
    '/api/v1/auth/logout',
    '/api/v1/auth/alterar-senha',
}
_PLATFORM_CONTEXT_SAFE_ENDPOINTS = {
    'auth_routes.me',
    'auth_routes.logout',
    'auth_routes.alterar_senha',
    'empresa_routes.index',
    'empresa_routes.criar',
    'empresa_routes.atualizar_qualquer',
}
_PLATFORM_CONTEXT_SAFE_ENDPOINT_PREFIXES = (
    'platform_routes.',
    'platform_worker_routes.',
    'regulatory_tariff_routes.',
)
# Endpoints que so mutam o cookie de view ou a propria sessao/senha do
# usuario logado (nunca dado de tenant) -- por isso ficam de fora do
# bloqueio global de escrita do platform_worker. alterar_senha precisa
# ficar aqui pra nao travar o must_change_password obrigatorio do worker
# (deadlock: sem isso a troca de senha nunca passa do bloqueio de escrita);
# logout precisa ficar aqui pra invalidar a sessao (bump de session_version)
# de verdade no servidor, nao so limpar cookie no cliente.
_PLATFORM_WORKER_WRITE_EXEMPT_ENDPOINTS = {
    'platform_routes.entrar_na_empresa',
    'platform_routes.sair_da_empresa',
    'auth_routes.alterar_senha',
    'auth_routes.logout',
}


def _is_platform_context_safe_endpoint(endpoint: str | None) -> bool:
    # Deixe o Flask responder normalmente (404/405) quando nenhuma rota foi
    # resolvida. O guard de contexto não deve transformar caminhos inexistentes
    # em respostas que revelem a existência de um handler.
    if endpoint is None:
        return True
    if endpoint in _PLATFORM_CONTEXT_SAFE_ENDPOINTS:
        return True
    if endpoint == 'billing_pdf_lab_routes.diagnose_pdf':
        return True
    if endpoint.startswith('platform_billing_calculation_routes.'):
        return isinstance(request.view_args, dict) and 'empresa_id' in request.view_args
    return endpoint.startswith(_PLATFORM_CONTEXT_SAFE_ENDPOINT_PREFIXES)


def hash_password(raw_password: str) -> str:
    return generate_password_hash(raw_password)


def verify_password(raw_password: str, password_hash: str) -> bool:
    return check_password_hash(password_hash, raw_password)


def _get_serializer() -> URLSafeTimedSerializer:
    if not Config.SECRET_KEY:
        raise RuntimeError(
            'SECRET_KEY nao configurada no .env. Gere uma com: '
            'python -c "import secrets; print(secrets.token_hex(32))"'
        )
    return URLSafeTimedSerializer(Config.SECRET_KEY)


def generate_token(user_id: int) -> str:
    from models.user import User
    user = db.session.get(User, user_id)
    if not user:
        raise ValueError('Usuario nao encontrado.')
    return _get_serializer().dumps({'user_id': user_id, 'session_version': user.session_version})


def decode_token(token: str) -> dict | None:
    try:
        data = _get_serializer().loads(token, max_age=TOKEN_MAX_AGE_SECONDS)
        return data
    except (BadSignature, SignatureExpired):
        return None


def set_auth_cookies(response, token: str, remember: bool = False, csrf_token: str | None = None) -> str:
    is_prod = not Config.DEBUG

    # remember=False -> nao manda max_age nenhum -- vira "session cookie" de
    # verdade (o navegador apaga sozinho ao fechar), sem precisar de
    # localStorage/sessionStorage no frontend pra controlar isso. remember=True
    # usa o mesmo TTL que o proprio token ja tem (7 dias, TOKEN_MAX_AGE_SECONDS)
    # -- nao faz sentido o cookie durar mais que o token seria valido de qualquer jeito.
    cookie_max_age = TOKEN_MAX_AGE_SECONDS if remember else None

    csrf_token = csrf_token or secrets.token_urlsafe(32)
    response.set_cookie(
        COOKIE_NAME, token, httponly=True, secure=is_prod,
        samesite='None' if is_prod else 'Lax', max_age=cookie_max_age, path='/'
    )
    response.set_cookie(
        CSRF_COOKIE_NAME, csrf_token, httponly=False, secure=is_prod,
        samesite='None' if is_prod else 'Lax', max_age=cookie_max_age, path='/'
    )

    return csrf_token


def clear_auth_cookies(response) -> None:
    is_prod = not Config.DEBUG
    response.delete_cookie(COOKIE_NAME, path='/', samesite='None' if is_prod else 'Lax', secure=is_prod)
    response.delete_cookie(CSRF_COOKIE_NAME, path='/', samesite='None' if is_prod else 'Lax', secure=is_prod)

def sign_platform_view(user_id: int, empresa_id: int) -> str:
    """Cookie de contexto de plataforma assinado e amarrado ao usuario. Sem
    assinatura, um platform admin trocava de tenant editando o cookie e
    pulava a auditoria de /platform/empresas/<id>/entrar."""
    return _get_serializer().dumps({'u': user_id, 'e': empresa_id}, salt='platform-view')


def platform_view_from_cookie(value: str | None, user_id: int) -> int | None:
    if not value:
        return None
    try:
        data = _get_serializer().loads(value, max_age=TOKEN_MAX_AGE_SECONDS, salt='platform-view')
    except (BadSignature, SignatureExpired):
        return None
    if not isinstance(data, dict) or data.get('u') != user_id:
        return None
    empresa_id = data.get('e')
    return empresa_id if isinstance(empresa_id, int) else None


def set_platform_view_cookie(response, empresa_id: int, user_id: int) -> None:
    is_prod = not Config.DEBUG
    response.set_cookie(
        VIEW_COOKIE_NAME, sign_platform_view(user_id, empresa_id), httponly=True, secure=is_prod,
        samesite='None' if is_prod else 'Lax', max_age=TOKEN_MAX_AGE_SECONDS, path='/'
    )

def clear_platform_view_cookie(response) -> None:
    is_prod = not Config.DEBUG
    response.delete_cookie(VIEW_COOKIE_NAME, path='/', samesite='None' if is_prod else 'Lax', secure=is_prod)

def resolve_current_user_optional():
    """Mesma checagem de token de _require_auth, mas sem forçar 401 se não
    autenticado -- usada pelas rotas PÚBLICAS de OAuth (/authorize,
    /callback), que ficam de fora do middleware (o /callback é chamado
    pelo próprio Google, não dá pra exigir token nele) mas ainda assim
    precisam saber a empresa de quem iniciou o fluxo, quando disponível."""
    token = request.cookies.get(COOKIE_NAME)

    if not token:
        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            token = auth_header[len('Bearer '):]

    if not token:
        return None

    token_data = decode_token(token)
    if not token_data:
        return None

    from models.user import User
    user = db.session.get(User, token_data.get('user_id'))
    return user if user and user.status == 'ativo' and user.session_version == token_data.get('session_version') else None

def _registrar_pendencia_sessao_usuario_inativo(user) -> None:
    """Pendencia de erro (categoria Sistema) quando um usuario desativado
    tenta usar um token antigo. Roda ANTES de g.current_empresa_id existir --
    empresa_id vem explicito de user.empresa_id. Fail-safe obrigatorio: erro
    aqui jamais pode atrasar ou substituir o 401 que o middleware ja retorna."""
    try:
        from models.pendencia import Pendencia
        from services.automacao_regras import REGRA_SESSAO_USUARIO_INATIVO

        abertas = Pendencia.query.filter_by(
            empresa_id=user.empresa_id, status='aberta', categoria='Sistema',
        ).all()
        if any(
            isinstance(p.metadados, dict)
            and p.metadados.get('regra') == REGRA_SESSAO_USUARIO_INATIVO
            and p.metadados.get('userId') == user.id
            for p in abertas
        ):
            return
        db.session.add(Pendencia(
            empresa_id=user.empresa_id, tipo='erro', categoria='Sistema',
            origem='Automacao',
            titulo=f'Sessao de usuario desativado ({user.email}) em uso',
            descricao=(
                f'O usuario {user.email} esta com status "{user.status}" mas uma '
                f'sessao antiga tentou autenticar com token ja emitido.'
            ),
            prioridade='alta',
            metadados={'regra': REGRA_SESSAO_USUARIO_INATIVO, 'userId': user.id},
        ))
        db.session.commit()
    except Exception:
        db.session.rollback()


def register_auth_middleware(app, public_paths: set[str], public_path_prefixes: set[str] = frozenset()) -> None:
    @app.before_request
    def _require_auth():
        if request.method == 'OPTIONS':
            return None
        if request.path in public_paths:
            return None
        # Cobre rotas com parametro dinamico no path (ex.: /empresas/<slug>),
        # que nunca batem contra o set exato acima (ver comentario em app.py).
        # count('/') == 4 garante que so casa exatamente UM segmento depois
        # do prefixo (ex.: /api/v1/empresas/select), nao /api/v1/empresas/x/y.
        if request.method == 'GET' and any(
            request.path.startswith(prefix) and request.path.count('/') == prefix.count('/') + 1
            for prefix in public_path_prefixes
        ):
            return None

        token_from_cookie = request.cookies.get(COOKIE_NAME)
        token = token_from_cookie

        if not token:
            auth_header = request.headers.get('Authorization', '')
            if auth_header.startswith('Bearer '):
                token = auth_header[len('Bearer '):]

        if not token:
            return error_response('Token de autenticacao ausente.', 401)

        token_data = decode_token(token)
        if not token_data:
            return error_response('Token invalido ou expirado.', 401)

        from models.user import User
        from models.empresa import Empresa

        user = db.session.get(User, token_data.get('user_id'))
        if not user:
            return error_response('Usuario invalido ou inativo.', 401)
        if user.status != 'ativo':
            # Conta desativada/removida logicamente mas ainda existe -- so aqui
            # o tenant (empresa_id) e conhecido. Mismatch isolado de
            # session_version (logout/troca de senha normal) NAO entra aqui.
            _registrar_pendencia_sessao_usuario_inativo(user)
            return error_response('Usuario invalido ou inativo.', 401)
        if user.session_version != token_data.get('session_version'):
            return error_response('Usuario invalido ou inativo.', 401)

        # A partir daqui, toda query contra um model com TenantMixin
        # (Client, ConsumerUnit, Plant etc.) já vem filtrada por essa
        # empresa automaticamente -- ver extensions.py.
        g.current_user = user
        g.current_empresa_id = user.empresa_id
        g.current_role = user.role
        g.current_empresa = db.session.get(Empresa, user.empresa_id) if user.empresa_id is not None else None
        g.platform_view_empresa_id = None

        # Bloqueio global de escrita do platform_worker: fiscalizacao e
        # somente leitura em qualquer rota de tenant, sem excecao por rota --
        # as duas excecoes (entrar/sair) so mutam o cookie de view, nunca
        # dado de tenant.
        if (
            user.is_platform_worker
            and request.method not in _SAFE_METHODS
            and request.endpoint not in _PLATFORM_WORKER_WRITE_EXEMPT_ENDPOINTS
        ):
            return error_response('Acesso de fiscalizacao e somente leitura.', 403, code='PLATFORM_WORKER_READ_ONLY')

        # Platform admin "dentro" de uma empresa (ver routes/platform_routes.py):
        # sobrescreve g.current_empresa_id só pra esta requisição -- toda rota
        # existente (clients, plants, ucs, documents...) passa a enxergar a
        # empresa escolhida automaticamente, sem precisar de rota duplicada.
        # Cookie sozinho nunca é suficiente: só vale se o USUÁRIO LOGADO
        # (não o cookie) for is_platform_admin de verdade. platform_worker
        # tem o mesmo direito de "entrar" numa empresa (view somente leitura,
        # ver bloqueio de escrita acima) e o mesmo gate de contexto obrigatorio.
        if user.is_platform_admin or user.is_platform_worker:
            view_empresa_id = platform_view_from_cookie(request.cookies.get(VIEW_COOKIE_NAME), user.id)
            if view_empresa_id is not None:
                empresa_visualizada = db.session.get(Empresa, view_empresa_id)
                if empresa_visualizada:
                    g.current_empresa_id = empresa_visualizada.id
                    g.current_empresa = empresa_visualizada
                    g.platform_view_empresa_id = empresa_visualizada.id

            if (
                g.platform_view_empresa_id is None
                and not _is_platform_context_safe_endpoint(request.endpoint)
            ):
                return error_response(
                    'Entre explicitamente em uma empresa para acessar recursos operacionais.',
                    403,
                    code='PLATFORM_TENANT_CONTEXT_REQUIRED',
                )

        if user.must_change_password and request.path not in _PASSWORD_CHANGE_SAFE_PATHS:
            return error_response(
                'Troca de senha obrigatoria antes de continuar.',
                403,
                code='PASSWORD_CHANGE_REQUIRED',
            )

        if token_from_cookie and request.method not in _SAFE_METHODS:
            csrf_cookie = request.cookies.get(CSRF_COOKIE_NAME)
            csrf_header = request.headers.get('X-CSRF-Token')
            if not csrf_cookie or not csrf_header or csrf_cookie != csrf_header:
                return error_response('Token CSRF ausente ou invalido.', 403)

        return None
