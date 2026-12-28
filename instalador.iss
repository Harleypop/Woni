; Instalador do Woni (Inno Setup 6).
; O GitHub Actions compila com:  ISCC /DVersao=1.5.123 /DPasta="dist\Woni" instalador.iss
; Instala só para o usuário atual (sem pedir administrador) em %LOCALAPPDATA%\Programs\Woni,
; para o botão "Atualizar e reabrir" do programa continuar conseguindo trocar os arquivos sozinho.

#ifndef Versao
  #define Versao "1.0"
#endif
#ifndef Pasta
  #define Pasta "dist\Woni"
#endif

[Setup]
AppId={{6E2B1C4A-5F3D-4B8E-9A71-2C0D5E8F4A11}
AppName=Woni
AppVersion={#Versao}
AppVerName=Woni {#Versao}
AppPublisher=Woni
AppPublisherURL=https://github.com/Harleypop/woni
DefaultDirName={autopf}\Woni
DefaultGroupName=Woni
; o app se chamava Shark Downloader: mesmo AppId (atualiza a instalação antiga), mas na pasta com o nome novo
UsePreviousAppDir=no
UsePreviousGroup=no
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=Woni-Setup
SetupIconFile=icone.ico
UninstallDisplayIcon={app}\Woni.exe
UninstallDisplayName=Woni
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
; fecha o Woni aberto (também quando está perto do relógio) antes de trocar os arquivos
AppMutex=Local\Woni_UmaCopia,Local\SharkDownloader_UmaCopia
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
; e da versão 1.6, que se chamava Woni Downloader
Type: filesandordirs; Name: "{autopf}\Woni Downloader"
Type: filesandordirs; Name: "{autoprograms}\Woni Downloader"
Type: files; Name: "{autodesktop}\Woni Downloader.lnk"

[Files]
Source: "{#Pasta}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Woni"; Filename: "{app}\Woni.exe"
Name: "{group}\Desinstalar o Woni"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Woni"; Filename: "{app}\Woni.exe"; Tasks: atalho

[Run]
Filename: "{app}\Woni.exe"; Description: "Abrir o Woni agora"; Flags: nowait postinstall skipifsilent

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
    Dados := ExpandConstant('{localappdata}\Woni');
    if not DirExists(Dados) then Dados := ExpandConstant('{localappdata}\SharkDownloader');
    if DirExists(Dados) and not UninstallSilent() then
      if MsgBox('Apagar também o histórico de downloads, os ajustes e o login do Telegram?',
                mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
        DelTree(Dados, True, True, True);
  end;
end;
