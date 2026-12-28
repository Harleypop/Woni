; Instalador do Woni Downloader (Inno Setup 6).
; O GitHub Actions compila com:  ISCC /DVersao=1.5.123 /DPasta="dist\Woni Downloader" instalador.iss
; Instala só para o usuário atual (sem pedir administrador) em %LOCALAPPDATA%\Programs\Woni Downloader,
; para o botão "Atualizar e reabrir" do programa continuar conseguindo trocar os arquivos sozinho.

#ifndef Versao
  #define Versao "1.0"
#endif
#ifndef Pasta
  #define Pasta "dist\Woni Downloader"
#endif

[Setup]
AppId={{6E2B1C4A-5F3D-4B8E-9A71-2C0D5E8F4A11}
AppName=Woni Downloader
AppVersion={#Versao}
AppVerName=Woni Downloader {#Versao}
AppPublisher=Woni Downloader
AppPublisherURL=https://github.com/Harleypop/shark-downloader
DefaultDirName={autopf}\Woni Downloader
DefaultGroupName=Woni Downloader
; o app se chamava Shark Downloader: mesmo AppId (atualiza a instalação antiga), mas na pasta com o nome novo
UsePreviousAppDir=no
UsePreviousGroup=no
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=Woni-Downloader-Setup
SetupIconFile=icone.ico
UninstallDisplayIcon={app}\Woni Downloader.exe
UninstallDisplayName=Woni Downloader
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
; fecha o Woni aberto (também quando está perto do relógio) antes de trocar os arquivos
AppMutex=Local\SharkDownloader_UmaCopia
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "atalho"; Description: "Criar atalho na área de trabalho"; GroupDescription: "Atalhos:"

[InstallDelete]
; restos de quando o programa se chamava Shark Downloader
Type: filesandordirs; Name: "{autopf}\Shark Downloader"
Type: filesandordirs; Name: "{autoprograms}\Shark Downloader"
Type: files; Name: "{autodesktop}\Shark Downloader.lnk"

[Files]
Source: "{#Pasta}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Woni Downloader"; Filename: "{app}\Woni Downloader.exe"
Name: "{group}\Desinstalar o Woni Downloader"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Woni Downloader"; Filename: "{app}\Woni Downloader.exe"; Tasks: atalho

[Run]
Filename: "{app}\Woni Downloader.exe"; Description: "Abrir o Woni Downloader agora"; Flags: nowait postinstall skipifsilent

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
