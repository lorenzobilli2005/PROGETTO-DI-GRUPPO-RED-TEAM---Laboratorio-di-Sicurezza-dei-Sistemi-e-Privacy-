$ErrorActionPreference = 'Continue'
$PSNativeCommandUseErrorActionPreference = $false

function Run-Check {
    param(
        [string] $Name,
        [string] $Command,
        [scriptblock] $Action
    )
    Write-Output "`n## $Name"
    Write-Output "COMANDO: $Command"
    try {
        & $Action 2>&1 | Out-String -Width 200 | Write-Output
    }
    catch {
        Write-Output "ERRORE: $($_.Exception.Message)"
    }
}

Write-Output 'PRE-FLIGHT DEL LABORATORIO OWASP JUICE SHOP'
Write-Output "Data locale: $(Get-Date -Format o)"
Write-Output 'Attivita: sole verifiche locali; nessun accesso al target.'

Run-Check 'Sistema operativo' 'Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,BuildNumber,OSArchitecture' {
    Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, BuildNumber, OSArchitecture | Format-List
}
Run-Check 'Privilegi' '[Security.Principal.WindowsPrincipal]...IsInRole(Administrator)' {
    $id = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($id)
    "Amministratore: $($principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator))"
}
Run-Check 'RAM e hypervisor' 'Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory,HypervisorPresent' {
    Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory, HypervisorPresent | Format-List
}
Run-Check 'Virtualizzazione CPU' 'Get-CimInstance Win32_Processor | Select-Object Name,VirtualizationFirmwareEnabled,SecondLevelAddressTranslationExtensions' {
    Get-CimInstance Win32_Processor | Select-Object Name, VirtualizationFirmwareEnabled, SecondLevelAddressTranslationExtensions | Format-List
}
Run-Check 'Strumenti sul PATH' 'Get-Command docker,wsl,winget,python,py,code,git,zap,java' {
    foreach ($name in @('docker','wsl','winget','python','py','code','git','zap','java')) {
        $item = Get-Command $name -ErrorAction SilentlyContinue
        if ($item) { "$name : $($item.Source)" } else { "$name : non trovato" }
    }
}
Run-Check 'WSL' 'wsl --version' { wsl --version; "exit code: $LASTEXITCODE" }
Run-Check 'Docker Desktop percorsi tipici' 'Test-Path standard Docker paths' {
    foreach ($path in @("$env:LOCALAPPDATA\Programs\DockerDesktop\Docker Desktop.exe", 'C:\Program Files\Docker\Docker\Docker Desktop.exe')) {
        "$path : $(Test-Path -LiteralPath $path)"
    }
}
Run-Check 'Docker service' 'Get-Service com.docker.service' {
    $service = Get-Service 'com.docker.service' -ErrorAction SilentlyContinue
    if ($service) { $service | Select-Object Name, Status, StartType | Format-List }
    else { 'com.docker.service : non trovato' }
}
Run-Check 'Python' 'python --version' { python --version; "exit code: $LASTEXITCODE" }
Run-Check 'Git' 'git --version' { git --version; "exit code: $LASTEXITCODE" }
Run-Check 'Winget' 'winget --version' { winget --version; "exit code: $LASTEXITCODE" }
Run-Check 'Browser installati' 'Read-ItemProperty Uninstall registry filtered for Chrome or Edge' {
    foreach ($base in @('HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*', 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*', 'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*')) {
        Get-ItemProperty $base -ErrorAction SilentlyContinue |
            Where-Object { $_.DisplayName -match '^(Google Chrome|Microsoft Edge)$' } |
            Select-Object DisplayName, DisplayVersion
    }
}
