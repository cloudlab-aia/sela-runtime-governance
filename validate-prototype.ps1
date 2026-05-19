Write-Host "SeLA Prototype Validation" -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan

function Write-Step {
    param(
        [string]$Number,
        [string]$Description
    )

    Write-Host "`n[$Number] $Description" -ForegroundColor Yellow
}

function Test-Service {
    param(
        [string]$Name,
        [int]$Port,
        [string]$Path,
        [int]$Timeout = 10
    )

    try {
        $url = "http://localhost:$Port$Path"

        $response = Invoke-RestMethod `
            -Uri $url `
            -Method Get `
            -TimeoutSec $Timeout

        Write-Host "  [OK] $Name" -ForegroundColor Green

        return $true
    }
    catch {
        Write-Host "  [FAILED] $Name" -ForegroundColor Red
        return $false
    }
}

Write-Step "1" "Stopping previous deployment"

docker-compose down -v 2>$null

Write-Host "  Previous containers removed." -ForegroundColor Gray

Write-Step "2" "Starting SeLA prototype"

docker-compose up --build -d

Write-Host "  Waiting for service initialization..." -ForegroundColor Gray

Start-Sleep -Seconds 25

Write-Step "3" "Validating container status"

docker-compose ps

Write-Step "4" "Checking service availability"

$services = @(
    @{ Name = "SeLA Orchestrator"; Port = 8000; Path = "/health" },
    @{ Name = "Anonymization Service"; Port = 8001; Path = "/health" },
    @{ Name = "Audit Service"; Port = 8002; Path = "/health" }
)

$validationResults = @()

foreach ($service in $services) {
    $result = Test-Service @service
    $validationResults += $result
}

Write-Step "5" "Creating executable agreement"

$agreementPayload = @{
    name = "Healthcare Research Agreement"
    parties = @{
        provider = "Hospital A"
        consumer = "Research Institution B"
    }
    data_type = "medical_records"
    purpose = "clinical_research"
    legal_basis = "consentimiento"
    anonymization_level = "high"
    duration_hours = 24
    maximum_volume = 1000
}

$agreementJson = $agreementPayload | ConvertTo-Json -Depth 5

try {

    $agreementResponse = Invoke-RestMethod `
        -Uri "http://localhost:8000/api/v1/agreements" `
        -Method Post `
        -Body $agreementJson `
        -ContentType "application/json" `
        -TimeoutSec 15

    $agreementId = $agreementResponse.agreement.id

    Write-Host "  Agreement created successfully." -ForegroundColor Green
    Write-Host "  Agreement ID: $agreementId" -ForegroundColor Gray
}
catch {
    Write-Host "  Agreement creation failed." -ForegroundColor Red
    $agreementId = $null
}

Write-Step "6" "Executing protected operation"

if ($agreementId) {

    $operationPayload = @{
        operation = "process_healthcare_data"
        data = @{
            name = "John Doe"
            email = "john@example.com"
            national_id = "12345678A"
            age = 35
        }
        parameters = @{
            processing_mode = "research"
        }
    }

    $operationJson = $operationPayload | ConvertTo-Json -Depth 5

    try {

        $operationResponse = Invoke-RestMethod `
            -Uri "http://localhost:8000/api/v1/agreements/$agreementId/execute" `
            -Method Post `
            -Body $operationJson `
            -ContentType "application/json" `
            -TimeoutSec 20

        Write-Host "  Protected operation completed." -ForegroundColor Green
    }
    catch {
        Write-Host "  Operation execution failed." -ForegroundColor Red
    }
}

Write-Step "7" "Checking audit traceability"

Test-Service `
    -Name "Audit Logs Endpoint" `
    -Port 8002 `
    -Path "/audit/logs"

Write-Step "8" "Prototype validation summary"

$successfulChecks = ($validationResults | Where-Object { $_ -eq $true }).Count
$totalChecks = $validationResults.Count

Write-Host ""
Write-Host "Validation completed." -ForegroundColor Cyan
Write-Host "Successful service checks: $successfulChecks / $totalChecks" -ForegroundColor White

if ($agreementId) {
    Write-Host "Executable agreement validation: successful" -ForegroundColor White
}

Write-Host ""
Write-Host "Available endpoints:" -ForegroundColor Yellow
Write-Host "  • http://localhost:8000/api/v1/info" -ForegroundColor White
Write-Host "  • http://localhost:8000/api/v1/infrastructure" -ForegroundColor White
Write-Host "  • http://localhost:8002/audit/logs" -ForegroundColor White

Write-Host ""
Write-Host "To stop the prototype:" -ForegroundColor Gray
Write-Host "docker-compose down" -ForegroundColor Gray