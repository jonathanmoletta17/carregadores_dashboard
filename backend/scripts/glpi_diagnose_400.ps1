# Diagnóstico GLPI 400 em /search/Item_Ticket
# Pré-requisitos: definir env vars API_URL, APP_TOKEN, USER_TOKEN

param(
    [string]$ItemsId1 = "4",
    [string]$ItemsId2 = "5",
    [string]$Inicio = "2025-09-12",
    [string]$Fim = "2025-10-12"
)

function Ensure-ApirestBase([string]$raw) {
    $b = $raw.TrimEnd('/')
    if ($b -match "/apirest\.php$") { return $b }
    return "$b/apirest.php"
}

function Out-Info($msg) { Write-Host "[INFO] $msg" }
function Out-Warn($msg) { Write-Warning "$msg" }

# Validar envs
if (-not $env:API_URL -and -not $env:GLPI_BASE_URL) {
    Out-Warn "API_URL ou GLPI_BASE_URL não definidos em env. Defina e reexecute."
    Out-Warn "Ex.: $env:API_URL = 'http://seu-glpi-host'"
    exit 2
}
if (-not $env:APP_TOKEN -and -not $env:GLPI_APP_TOKEN) {
    Out-Warn "APP_TOKEN/GLPI_APP_TOKEN não definidos."
    exit 2
}
if (-not $env:USER_TOKEN -and -not $env:GLPI_USER_TOKEN) {
    Out-Warn "USER_TOKEN/GLPI_USER_TOKEN não definidos."
    exit 2
}

$BASE_RAW = if ($env:GLPI_BASE_URL) { $env:GLPI_BASE_URL } else { $env:API_URL }
$BASE = Ensure-ApirestBase $BASE_RAW
$APP = if ($env:GLPI_APP_TOKEN) { $env:GLPI_APP_TOKEN } else { $env:APP_TOKEN }
$USR = if ($env:GLPI_USER_TOKEN) { $env:GLPI_USER_TOKEN } else { $env:USER_TOKEN }

Out-Info "Base: $BASE"

# Pasta de saída
$outDir = Join-Path -Path (Split-Path $PSScriptRoot -Parent) -ChildPath "output/glpi_diagnose_400"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

# 1) initSession
Out-Info "Iniciando sessão..."
$initUrl = "$BASE/initSession?get_full_session=true"
$initHeaders = @{ 'Content-Type'='application/json'; 'Authorization'="user_token $USR"; 'App-Token'=$APP }
$initResp = $null
try {
    $initResp = Invoke-WebRequest -Uri $initUrl -Headers $initHeaders -Method Get -TimeoutSec 20 -ErrorAction Stop
} catch {
    Out-Warn "initSession falhou: $($_.Exception.Message)"
}
$SESSION_TOKEN = $null
if ($initResp -and $initResp.Content) {
    try {
        $js = $initResp.Content | ConvertFrom-Json
        $SESSION_TOKEN = $js.session_token
        if (-not $SESSION_TOKEN) { $SESSION_TOKEN = $js.session.token }
        if (-not $SESSION_TOKEN) { $SESSION_TOKEN = $js.session.session_token }
    } catch {
        Out-Warn "Falha convertendo JSON do initSession."
    }
}
Out-Info "Session-Token: $SESSION_TOKEN"
if (-not $SESSION_TOKEN) {
    Out-Warn "Session-Token não obtido; interrompendo."
    exit 3
}

# 2) listSearchOptions Item_Ticket
Out-Info "Coletando listSearchOptions/Item_Ticket..."
$optsUrl = "$BASE/listSearchOptions/Item_Ticket"
$stdHeaders = @{ 'App-Token'=$APP; 'Session-Token'=$SESSION_TOKEN }
$optsResp = $null
try { $optsResp = Invoke-WebRequest -Uri $optsUrl -Headers $stdHeaders -Method Get -TimeoutSec 20 -ErrorAction Stop } catch {}
if ($optsResp) { $optsResp.Content | Out-File -FilePath (Join-Path $outDir 'listSearchOptions_Item_Ticket.json') -Encoding utf8 }
Out-Info "IDs típicos: itemtype=131, items_id=13, tickets_id=3, date_creation=15, date_mod=16 (confirme no JSON salvo)."

function Invoke-Search([string]$qs, [string]$label) {
    $url = "$BASE/search/Item_Ticket?$qs"
    try {
        $r = Invoke-WebRequest -Uri $url -Headers $stdHeaders -Method Get -TimeoutSec 30 -ErrorAction SilentlyContinue
        $status = if ($r) { $r.StatusCode } else { 0 }
        $body = if ($r) { $r.Content } else { '' }
        $file = Join-Path $outDir ("response_${label}.txt")
        "URL=$url`nSTATUS=$status`nBODY=`n$body" | Out-File -FilePath $file -Encoding utf8
        $isTokenMissing = ($body -match "ERROR_SESSION_TOKEN_MISSING")
        if ($status -eq 400 -and $isTokenMissing) {
            Out-Warn "[$label] 400 por token ausente/errado"
        } elseif ($status -eq 400) {
            Out-Warn "[$label] 400 provável parâmetro inválido (campo/valor)"
        } else {
            Out-Info "[$label] Status=$status"
        }
    } catch {
        Out-Warn "[$label] Falha: $($_.Exception.Message)"
    }
}

# 3) Sanity-check sem datas (items_id=$ItemsId1)
$qs_basic_1 = "criteria[0][field]=131&criteria[0][searchtype]=equals&criteria[0][value]=PluginGenericobjectCarregador&criteria[0][meta]=true&criteria[0][itemtype]=Item_Ticket&criteria[1][field]=13&criteria[1][searchtype]=equals&criteria[1][value]=$ItemsId1&criteria[1][meta]=true&criteria[1][itemtype]=Item_Ticket&forcedisplay[]=1&forcedisplay[]=3&forcedisplay[]=13&forcedisplay[]=15&forcedisplay[]=16&forcedisplay[]=id&forcedisplay[]=tickets_id&forcedisplay[]=items_id&forcedisplay[]=date_creation&forcedisplay[]=date_mod&range=0-200&withsubentities=1"
Invoke-Search $qs_basic_1 "basic_items_${ItemsId1}"

# 3b) Sanity-check sem datas (items_id=$ItemsId2)
$qs_basic_2 = $qs_basic_1.Replace("value=$ItemsId1", "value=$ItemsId2")
Invoke-Search $qs_basic_2 "basic_items_${ItemsId2}"

# 4) Com período em date_creation
$qs_period = "criteria[0][field]=131&criteria[0][searchtype]=equals&criteria[0][value]=PluginGenericobjectCarregador&criteria[0][meta]=true&criteria[0][itemtype]=Item_Ticket&criteria[1][field]=13&criteria[1][searchtype]=equals&criteria[1][value]=$ItemsId1&criteria[1][meta]=true&criteria[1][itemtype]=Item_Ticket&criteria[2][field]=15&criteria[2][searchtype]=morethan&criteria[2][value]=$Inicio&criteria[3][field]=15&criteria[3][searchtype]=lessthan&criteria[3][value]=$Fim&forcedisplay[]=1&forcedisplay[]=3&forcedisplay[]=13&forcedisplay[]=15&forcedisplay[]=16&forcedisplay[]=id&forcedisplay[]=tickets_id&forcedisplay[]=items_id&forcedisplay[]=date_creation&forcedisplay[]=date_mod&range=0-200&withsubentities=1"
Invoke-Search $qs_period "period_${ItemsId1}_${Inicio}_${Fim}"

Out-Info "Saídas salvas em: $outDir"
Out-Info "Dica: se 400 persistir sem 'ERROR_SESSION_TOKEN_MISSING', verifique IDs/valores com listSearchOptions e ajuste criteria/forcedisplay."