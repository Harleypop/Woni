; Instalador do Shark Downloader (Inno Setup 6).
; O GitHub Actions compila com:  ISCC /DVersao=1.5.123 /DPasta="dist\Shark Downloader" instalador.iss
; Instala só para o usuário atual (sem pedir administrador) em %LOCALAPPDATA%\Programs\Shark Downloader,
; para o botão "Atualizar e reabrir" do programa continuar conseguindo trocar os arquivos sozinho.

#ifndef Versao
  #define Versao "1.0"
#endif
#ifndef Pasta
  #define Pasta "dist\Shark Downloader"
#endif

[Setup]
AppId={{6E2B1C4A-5F3D-4B8E-9A71-2C0D5E8F4A11}
AppName=Shark Downloader
AppVersion={#Versao}
AppVerName=Shark Downloader {#Versao}
AppPublisher=Shark Downloader
AppPublisherURL=https://github.com/Harleypop/shark-downloader
DefaultDirName={autopf}\Shark Downloader
DefaultGroupName=Shark Downloader
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=Shark-Downloader-Setup
SetupIconFile=icone.ico
UninstallDisplayIcon={app}\Shark Downloader.exe
UninstallDisplayName=Shark Downloader
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
; fecha o Shark aberto (também quando está perto do relógio) antes de trocar os arquivos
AppMutex=Local\SharkDownloader_UmaCopia
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "atalho"; Description: "Criar atalho na área de trabalho"; GroupDescription: "Atalhos:"

[Files]
Source: "{#Pasta}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Shark Downloader"; Filename: "{app}\Shark Downloader.exe"
Name: "{group}\Desinstalar o Shark Downloader"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Shark Downloader"; Filename: "{app}\Shark Downloader.exe"; Tasks: atalho

[Run]
Filename: "{app}\Shark Downloader.exe"; Description: "Abrir o Shark Downloader agora"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; arquivos que o próprio programa cria ao lado do .exe ao se atualizar
Type: filesandordirs; Name: "{app}"

[Code]
// Ao desinstalar, pergunta se apaga também o histórico, os ajustes e o login do Telegram.
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Dados: String;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    Dados := ExpandConstant('{localappdata}\SharkDownloader');
    if DirExists(Dados) and not UninstallSilent() then
      if MsgBox('Apagar também o histórico de downloads, os ajustes e o login do Telegram?',
                mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
        DelTree(Dados, True, True, True);
  end;
end;
