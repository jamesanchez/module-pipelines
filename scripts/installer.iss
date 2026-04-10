; Redlook Dashboard - Inno Setup Script
#define MyAppName "Redlook Dashboard"
#define MyAppPublisher "Sensia Solutions"
#define MyAppExeName "start_service.bat"

[Setup]
AppId={{RL-DASHBOARD-SENSIA-2026}}
AppName={#MyAppName}
AppVersion={#AppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\Sensia\RedlookDashboard
DefaultGroupName=Sensia Solutions
; --- Visuals ---
SetupIconFile=favicon.ico
;WizardImageFile=logo-wizard.bmp
;WizardSmallImageFile=favicon.ico
WindowVisible=no
BackColor=$00222222
BackColor2=$00000000
; --- Output ---
OutputDir=.\Output
OutputBaseFilename=Redlook_Dashboard_Setup_{#AppVersion}
Compression=lzma
SolidCompression=yes
PrivilegesRequired=admin

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Files]
; Copia todo el contenido del repositorio (ajustado para el pipeline)
Source: "{#SourcePath}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs
;Source: "..\source_code\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "favicon.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\infra\compose\start.bat"; IconFilename: "{app}\favicon.ico"
Name: "{commondesktop}\{#MyAppName}"; Filename: "{app}\infra\compose\start.bat"; IconFilename: "{app}\favicon.ico"

[Run]
; Levantar el dashboard automáticamente al finalizar
Filename: "cmd.exe"; \
    Parameters: "/c docker compose -f ""{app}\infra\compose\docker-compose.yml"" up -d"; \
    WorkingDir: "{app}\infra\compose"; \
    Flags: postinstall nowait runhidden skipifsilent; \
    Description: "Levantar servicios de Redlook Dashboard"

[Code]
function InitializeSetup(): Boolean;
var
  ErrorCode: Integer;
  InstallDocker: Integer;
  RedLookInstalled: Integer;
  RedLookPath: String;
begin
  Result := True;
  
  // 1. Validar si RedLook CMS está instalado
  RedLookInstalled := 0;
  RedLookPath := '';
  
  // Buscar en rutas comunes de instalación
  if DirExists('C:\Program Files\RedLook') then
  begin
    RedLookInstalled := 1;
    RedLookPath := 'C:\Program Files\RedLook';
  end
  else if DirExists('C:\Program Files (x86)\RedLook') then
  begin
    RedLookInstalled := 1;
    RedLookPath := 'C:\Program Files (x86)\RedLook';
  end
  else if DirExists('C:\RedLook') then
  begin
    RedLookInstalled := 1;
    RedLookPath := 'C:\RedLook';
  end;
  
  // Mostrar resultado de validación de RedLook
  if RedLookInstalled = 1 then
  begin
    MsgBox('RedLook CMS detectado en: ' + RedLookPath + #13#10 + 
      'Continuando con la instalación...', mbInformation, MB_OK);
  end
  else
  begin
    MsgBox(' RedLook CMS no ha sido detectado en el sistema.' + #13#10 + #13#10 +
      'RedLook Dashboard requiere RedLook CMS para funcionar correctamente.' + #13#10 + #13#10 +
      'La instalación continuará, pero algunas funciones pueden no estar disponibles.' + #13#10 + #13#10 +
      'Por favor, instale RedLook CMS y luego ejecute este instalador nuevamente.',
      mbWarning, MB_OK);
  end;
  
  // 2. Validar si Docker está instalado
  if not Exec('cmd.exe', '/c docker --version', '', SW_HIDE, ewWaitUntilTerminated, ErrorCode) or (ErrorCode <> 0) then
  begin
    if RedLookInstalled = 1 then
    begin
      InstallDocker := MsgBox('RedLook CMS detectado, pero Docker Desktop no ha sido encontrado.' + #13#10#13#10 +
        'RedLook Dashboard requiere Docker para funcionar correctamente.' + #13#10#13#10 +
        '¿Desea descargar el instalador oficial de Docker ahora?',
        mbConfirmation, MB_YESNO);
    end
    else
    begin
      InstallDocker := MsgBox('Docker Desktop no ha sido detectado.' + #13#10#13#10 +
        'RedLook Dashboard requiere Docker para funcionar correctamente.' + #13#10#13#10 +
        '¿Desea descargar el instalador oficial de Docker ahora?',
        mbConfirmation, MB_YESNO);
    end;

    if InstallDocker = idYes then
    begin
      ShellExec('open', 'https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe', '', SW_SHOWNORMAL, ewNoWait, ErrorCode);
      MsgBox('Se ha abierto el navegador. Por favor, instale Docker y luego ejecute este instalador nuevamente.', mbInformation, MB_OK);
      Result := False;
    end
    else
    begin
      if RedLookInstalled = 1 then
      begin
        MsgBox('Continuando con la instalación sin Docker.' + #13#10 + 
          'RedLook Dashboard se instalará, pero los servicios no se levantarán automáticamente.' + #13#10 +
          'Por favor, instale Docker manualmente para activar todas las funcionalidades.',
          mbInformation, MB_OK);
      end
      else
      begin
        MsgBox('No es posible continuar con la instalación sin Docker ni RedLook CMS.' + #13#10 +
          'Por favor, instale ambos requisitos y luego ejecute este instalador nuevamente.',
          mbError, MB_OK);
        Result := False;
      end;
    end;
  end
  else
  begin
    MsgBox(' Docker detectado. RedLook Dashboard se instalará correctamente.', mbInformation, MB_OK);
  end;
end;
