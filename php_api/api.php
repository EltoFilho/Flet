<?php
// api.php - exemplo simples para hospedar no InfinityFree
// Faça upload para public_html/api.php e ajuste API_KEY e DB credenciais

header('Content-Type: application/json');
// Habilitar CORS para desenvolvimento (em produção restringir origem)
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

// Config - ajuste conforme seu ambiente no InfinityFree
define('DB_HOST', 'sql208.infinityfree.com');
define('DB_USER', 'if0_39786023');
define('DB_PASS', 'S66sisYN63gwE');
define('DB_NAME', 'if0_39786023_cuidar_com_reflexo');

// Chave simples para autenticação entre seu app e a API (mantenha secreta!)
define('API_KEY', 'SomaZoi-API-Key-2910');

// helper para saída JSON
function json_ok($data = [])
{
    echo json_encode(array_merge(['success' => true], (array)$data));
    exit;
}

function json_err($msg = 'error', $code = 400)
{
    http_response_code($code);
    echo json_encode(['success' => false, 'error' => $msg]);
    exit;
}

$action = $_REQUEST['action'] ?? null;
$api_key = $_REQUEST['api_key'] ?? null;

if (!$action) json_err('missing action', 400);
if (!API_KEY || $api_key !== API_KEY) json_err('invalid api_key', 401);

$mysqli = new mysqli(DB_HOST, DB_USER, DB_PASS, DB_NAME);
if ($mysqli->connect_errno) {
    json_err('db_connect_error: ' . $mysqli->connect_error, 500);
}

// --------- USUÁRIOS ---------
if ($action === 'buscar_usuarios') {
    $res = $mysqli->query("SELECT nome, sobrenome, endereco, telefone, data_nascimento, email, senha, tipo FROM usuarios");
    $out = [];
    while ($row = $res->fetch_assoc()) {
        $out[] = [
            'nome' => trim($row['nome'] . ' ' . $row['sobrenome']),
            'sobrenome' => $row['sobrenome'],
            'endereco' => $row['endereco'],
            'telefone' => $row['telefone'],
            'data_nascimento' => $row['data_nascimento'],
            'email' => $row['email'],
            'senha' => $row['senha'],
            'tipo' => $row['tipo']
        ];
    }
    json_ok(['usuarios' => $out]);
}

if ($action === 'buscar_usuario_por_email') {
    $email = $_REQUEST['email'] ?? '';
    if (!$email) json_err('missing email');
    $stmt = $mysqli->prepare("SELECT nome, sobrenome, endereco, telefone, data_nascimento, email, senha, tipo FROM usuarios WHERE email = ? LIMIT 1");
    $stmt->bind_param('s', $email);
    $stmt->execute();
    $r = $stmt->get_result()->fetch_assoc();
    if (!$r) json_ok(['usuario' => null]);
    json_ok(['usuario' => [
        'nome' => trim($r['nome'] . ' ' . $r['sobrenome']),
        'sobrenome' => $r['sobrenome'],
        'endereco' => $r['endereco'],
        'telefone' => $r['telefone'],
        'data_nascimento' => $r['data_nascimento'],
        'email' => $r['email'],
        'senha' => $r['senha'],
        'tipo' => $r['tipo']
    ]]);
}

if ($action === 'salvar_usuario') {
    $payload = json_decode(file_get_contents('php://input'), true);
    if (!$payload) json_err('missing payload');
    $nome = $payload['nome'] ?? '';
    $sobrenome = $payload['sobrenome'] ?? '';
    $endereco = $payload['endereco'] ?? '';
    $telefone = $payload['telefone'] ?? '';
    $data_nascimento = $payload['data_nascimento'] ?? '';
    $email = $payload['email'] ?? '';
    $senha = $payload['senha'] ?? '';
    $tipo = $payload['tipo'] ?? 'cuidador';
    if (!$nome || !$email || !$senha) json_err('missing required fields');

    $stmt = $mysqli->prepare("INSERT INTO usuarios (nome, sobrenome, endereco, telefone, data_nascimento, email, senha, tipo) VALUES (?, ?, ?, ?, ?, ?, ?, ?)");
    $stmt->bind_param('ssssssss', $nome, $sobrenome, $endereco, $telefone, $data_nascimento, $email, $senha, $tipo);
    if ($stmt->execute()) {
        json_ok(['id' => $stmt->insert_id]);
    } else {
        json_err('db_insert_error: ' . $stmt->error, 500);
    }
}

if ($action === 'verificar_login') {
    $payload = json_decode(file_get_contents('php://input'), true);
    $email = $payload['email'] ?? '';
    $senha = $payload['senha'] ?? '';
    if (!$email || !$senha) json_err('missing fields');
    $stmt = $mysqli->prepare("SELECT nome, sobrenome, endereco, telefone, data_nascimento, email, senha, tipo FROM usuarios WHERE email = ? AND senha = ? LIMIT 1");
    $stmt->bind_param('ss', $email, $senha);
    $stmt->execute();
    $r = $stmt->get_result()->fetch_assoc();
    if (!$r) json_ok(['usuario' => null]);
    json_ok(['usuario' => [
        'nome' => trim($r['nome'] . ' ' . $r['sobrenome']),
        'sobrenome' => $r['sobrenome'],
        'endereco' => $r['endereco'],
        'telefone' => $r['telefone'],
        'data_nascimento' => $r['data_nascimento'],
        'email' => $r['email'],
        'senha' => $r['senha'],
        'tipo' => $r['tipo']
    ]]);
}

// --------- TAREFAS ---------
if ($action === 'buscar_tarefas') {
    $res = $mysqli->query("SELECT id, nome_idoso, descricao, data, horario, agendamento_completo, frequencia, usuario_email, data_criacao, status, data_conclusao, data_edicao FROM tarefas ORDER BY data_criacao DESC");
    $out = [];
    while ($row = $res->fetch_assoc()) {
        $out[] = $row;
    }
    json_ok(['tarefas' => $out]);
}

if ($action === 'salvar_tarefa') {
    $payload = json_decode(file_get_contents('php://input'), true);
    if (!$payload) json_err('missing payload');
    $stmt = $mysqli->prepare("INSERT INTO tarefas (nome_idoso, descricao, data, horario, agendamento_completo, frequencia, usuario_email, data_criacao, status, data_conclusao, data_edicao) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)");
    $stmt->bind_param('sssssssssss', $payload['nome_idoso'], $payload['descricao'], $payload['data'], $payload['horario'], $payload['agendamento_completo'], $payload['frequencia'], $payload['usuario'], $payload['data_criacao'], $payload['status'], $payload['data_conclusao'], $payload['data_edicao']);
    if ($stmt->execute()) {
        json_ok(['id' => $stmt->insert_id]);
    } else {
        json_err('db_insert_error: ' . $stmt->error, 500);
    }
}

if ($action === 'excluir_tarefa') {
    $payload = json_decode(file_get_contents('php://input'), true);
    $id = (int)($payload['tarefa_id'] ?? 0);
    if (!$id) json_err('missing id');
    $stmt = $mysqli->prepare("DELETE FROM tarefas WHERE id = ?");
    $stmt->bind_param('i', $id);
    if ($stmt->execute()) {
        json_ok(['deleted' => $stmt->affected_rows]);
    } else {
        json_err('db_delete_error: ' . $stmt->error, 500);
    }
}

// se nenhuma ação casar
json_err('unknown action', 400);
