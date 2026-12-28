; Instalador da tradução PT-BR de Binary Domain (Steam)
; Compilar: ISCC.exe BinaryDomain_PTBR.iss   (antes: ferramentas\aplica.py, ferramentas\monta_2d.py e ferramentas\monta_instalador.py)
; Troca 3 arquivos: 2d.par (imagens), string_tbl\string_tbl_en.stb e update\string_tbl_patch_en.stb (textos; o português entra no lugar do inglês).
; Originais em PTBR_Traducao\original. Desinstalar devolve os originais.

#define AppVer "1.0"
#define Repo "BinaryDomain-PTBR"

#ifdef Teste
  #define MeuId "{{DF9EAE80-0000-40A9-86F3-203750000BAA}"
#else
  #define MeuId "{{27E1A1EE-5B0F-4D3F-8D79-E6E92FC6964C}"
#endif

[Setup]
AppId={#MeuId}
AppName=Binary Domain - Tradução PT-BR
AppVersion={#AppVer}
AppVerName=Binary Domain - Tradução PT-BR {#AppVer}
AppPublisher=Flash21
DefaultDirName={code:GetGameDir}
AppendDefaultDirName=no
DirExistsWarning=no
DisableProgramGroupPage=yes
UsePreviousAppDir=no
DisableWelcomePage=no
DisableDirPage=yes
DisableReadyPage=no
UninstallFilesDir={app}\PTBR_Traducao
UninstallDisplayName=Binary Domain - Tradução PT-BR
#ifdef Teste
PrivilegesRequired=lowest
#else
PrivilegesRequired=admin
#endif
WizardStyle=modern
WizardImageFile=imagens\wizard.bmp
WizardSmallImageFile=imagens\wizard_pequena.bmp
SetupIconFile=imagens\icone.ico
UninstallDisplayIcon={uninstallexe}
Compression=lzma2/max
SolidCompression=yes
LZMANumBlockThreads=4
OutputDir=saida
#ifdef Teste
OutputBaseFilename=teste
#else
OutputBaseFilename=BinaryDomain_Traducao_PTBR_v{#AppVer}
#endif
ShowLanguageDialog=no

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Messages]
WelcomeLabel2=Este assistente vai instalar em Binary Domain (versão Steam) a tradução para português do Brasil, feita do zero a partir do inglês, sem cortes nem suavizações.%n%nTextos: legendas da história e dos combates, Sistema de Consequências, menus, opções, tutoriais, loja, habilidades, fichas e conquistas, além das imagens com texto (menus, capítulos, armas, ações e telas do modo online), refeitas com as letras do próprio jogo.%n%nFeche o jogo antes de continuar.
FinishedHeadingLabel=Tradução instalada!
FinishedLabel=É só abrir o jogo pela Steam. O português entra no lugar do inglês (deixe o jogo em inglês na Steam, que é o padrão).%n%nOs comandos de voz pelo microfone continuam sendo falados em inglês.%n%nAs conquistas da Steam e o jogo salvo não são afetados. Se a Steam restaurar os arquivos, execute este instalador de novo.
FinishedLabelNoIcons=É só abrir o jogo pela Steam. O português entra no lugar do inglês (deixe o jogo em inglês na Steam, que é o padrão).%n%nOs comandos de voz pelo microfone continuam sendo falados em inglês.%n%nAs conquistas da Steam e o jogo salvo não são afetados. Se a Steam restaurar os arquivos, execute este instalador de novo.
BeveledLabel=Tradução PT-BR: Flash21

[Files]
Source: "arquivos\*"; DestDir: "{app}"; Flags: ignoreversion uninsneveruninstall overwritereadonly recursesubdirs createallsubdirs
Source: "imagens\creditos.bmp"; DestDir: "{tmp}"; Flags: dontcopy
Source: "LEIAME.txt"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion isreadme

[UninstallDelete]
Type: filesandordirs; Name: "{app}\PTBR_Traducao"

[Code]
const
  GAMEDIR = 'Binary Domain';
  GAMEEXE = 'BinaryDomain.exe';
  PASTA = '';
  GAM = '2d.par';
  GUARDA = 'PTBR_Traducao\original\';
  MARCA = 'PTBR_Traducao\instalado.ini';

var
  Lista, ShaO, ShaP: TArrayOfString;
  ExePage: TInputFileWizardPage;
  StatusLabel: TNewStaticText;
  Mexeu, Pronto: Boolean;

procedure InitLista;
begin
  if GetArrayLength(Lista) > 0 then exit;
  SetArrayLength(Lista, 3); SetArrayLength(ShaO, 3); SetArrayLength(ShaP, 3);
  Lista[0] := '2d.par'; ShaO[0] := '472dedb4ddeb10624bff69699bf1a27a846895c2'; ShaP[0] := '39b8fbe943c09085cb3fd6fef90208e305f5101c';
  Lista[1] := 'string_tbl\string_tbl_en.stb'; ShaO[1] := 'a85d955ef6c16d91b2c73d971530f8a248cec631'; ShaP[1] := '45cf520f6a1a3edec0afda188c67c22805ce255d';
  Lista[2] := 'update\string_tbl_patch_en.stb'; ShaO[2] := '91fef52e143b6c730d06ce5706625972b96c4679'; ShaP[2] := '29b8e173edf64f978b181e9dbc4350f66da04d0c';
end;

function JogoEm(Dir: String): Boolean;
begin
  Result := FileExists(AddBackslash(Dir) + GAMEEXE) and
            FileExists(AddBackslash(Dir) + PASTA + GAM) and
            FileExists(AddBackslash(Dir) + 'string_tbl\string_tbl_en.stb');
end;

function SteamLibDir(Lib: String): String;
begin
  Result := AddBackslash(Lib) + 'steamapps\common\' + GAMEDIR;
end;

// procura nas bibliotecas da Steam e em caminhos comuns de todas as unidades
function BuscaJogo: String;
var
  Steam, Line, P: String;
  Lines: TArrayOfString;
  I, A, B: Integer;
  L: Char;
begin
  Result := '';
  if not RegQueryStringValue(HKCU, 'Software\Valve\Steam', 'SteamPath', Steam) then
    if not RegQueryStringValue(HKLM, 'SOFTWARE\WOW6432Node\Valve\Steam', 'InstallPath', Steam) then
      Steam := '';
  StringChangeEx(Steam, '/', '\', True);
  if (Steam <> '') and JogoEm(SteamLibDir(Steam)) then begin
    Result := SteamLibDir(Steam); exit;
  end;
  if (Steam <> '') and LoadStringsFromFile(AddBackslash(Steam) + 'steamapps\libraryfolders.vdf', Lines) then
    for I := 0 to GetArrayLength(Lines) - 1 do begin
      Line := Trim(Lines[I]);
      if Pos('"path"', Line) = 1 then begin
        P := Copy(Line, 7, Length(Line));
        A := Pos('"', P);
        if A > 0 then begin
          P := Copy(P, A + 1, Length(P));
          B := Pos('"', P);
          if B > 0 then begin
            P := Copy(P, 1, B - 1);
            StringChangeEx(P, '\\', '\', True);
            if JogoEm(SteamLibDir(P)) then begin
              Result := SteamLibDir(P); exit;
            end;
          end;
        end;
      end;
    end;
  for I := Ord('C') to Ord('Z') do begin
    L := Chr(I);
    if not DirExists(L + ':\') then continue;
    if JogoEm(SteamLibDir(L + ':\Program Files (x86)\Steam')) then Result := SteamLibDir(L + ':\Program Files (x86)\Steam')
    else if JogoEm(SteamLibDir(L + ':\Program Files\Steam')) then Result := SteamLibDir(L + ':\Program Files\Steam')
    else if JogoEm(SteamLibDir(L + ':\SteamLibrary')) then Result := SteamLibDir(L + ':\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Steam')) then Result := SteamLibDir(L + ':\Steam')
    else if JogoEm(SteamLibDir(L + ':\Games\SteamLibrary')) then Result := SteamLibDir(L + ':\Games\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Games\Steam')) then Result := SteamLibDir(L + ':\Games\Steam')
    else if JogoEm(SteamLibDir(L + ':\Jogos\SteamLibrary')) then Result := SteamLibDir(L + ':\Jogos\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Jogos\Steam')) then Result := SteamLibDir(L + ':\Jogos\Steam');
    if Result <> '' then exit;
  end;
end;

function GetGameDir(Param: String): String;
begin
  Result := BuscaJogo;
  if Result = '' then Result := ExpandConstant('{commonpf32}\Steam\steamapps\common\') + GAMEDIR;
end;

procedure AtualizaStatus(Achou: Boolean);
begin
  if Achou then
    StatusLabel.Caption := 'Jogo encontrado automaticamente. Confira o caminho acima e clique em Avançar.'
  else
    StatusLabel.Caption := 'Não encontrei o jogo automaticamente. Clique em Procurar e selecione o "' + GAMEEXE + '".';
end;

procedure BuscaClick(Sender: TObject);
var
  D: String;
begin
  StatusLabel.Caption := 'Procurando...';
  D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

procedure FaixaCreditos(Pagina: TNewNotebookPage; Texto: TNewStaticText);
var
  Img: TBitmapImage;
begin
  Img := TBitmapImage.Create(WizardForm);
  Img.Parent := Pagina;
  Img.Stretch := True;
  Img.Left := Texto.Left;
  Img.Width := Texto.Width;
  Img.Height := Img.Width * 120 div 760;
  Img.Top := Pagina.Height - Img.Height - ScaleY(14);
  Img.Bitmap.LoadFromFile(ExpandConstant('{tmp}\creditos.bmp'));
  if Texto.Top + Texto.Height > Img.Top - ScaleY(6) then
    Texto.Height := Img.Top - ScaleY(6) - Texto.Top;
end;

procedure AbreApoio(Sender: TObject);
var
  Err: Integer;
begin
  ShellExecAsOriginalUser('open', 'https://livepix.gg/flash21', '', '', SW_SHOWNORMAL, ewNoWait, Err);
end;

procedure AbreRepo(Sender: TObject);
var
  Err: Integer;
begin
  ShellExecAsOriginalUser('open', 'https://github.com/Flash2021/{#Repo}', '', '', SW_SHOWNORMAL, ewNoWait, Err);
end;

function CriaLink(Y: Integer; Texto: String): TNewStaticText;
begin
  Result := TNewStaticText.Create(WizardForm);
  Result.Parent := WizardForm.FinishedPage;
  Result.Left := WizardForm.FinishedLabel.Left;
  Result.Top := Y;
  Result.Caption := Texto;
  Result.Font.Color := clBlue;
  Result.Font.Style := [fsUnderline];
  Result.Cursor := crHand;
end;

procedure LinksApoio;
var
  Y: Integer;
  L: TNewStaticText;
begin
  { logo acima da faixa de créditos (mesma conta de FaixaCreditos) }
  Y := WizardForm.FinishedPage.Height - (WizardForm.FinishedLabel.Width * 120 div 760) - ScaleY(14) - ScaleY(8) - ScaleY(34);
  L := CriaLink(Y, 'Apoie o tradutor (opcional): livepix.gg/flash21');
  L.OnClick := @AbreApoio;
  L := CriaLink(Y + ScaleY(17), 'Arquivos da tradução no GitHub');
  L.OnClick := @AbreRepo;
  if WizardForm.FinishedLabel.Top + WizardForm.FinishedLabel.Height > Y - ScaleY(6) then
    WizardForm.FinishedLabel.Height := Y - ScaleY(6) - WizardForm.FinishedLabel.Top;
end;

procedure InitializeWizard;
var
  D: String;
  Btn: TNewButton;
begin
  ExtractTemporaryFile('creditos.bmp');
  FaixaCreditos(WizardForm.WelcomePage, WizardForm.WelcomeLabel2);
  FaixaCreditos(WizardForm.FinishedPage, WizardForm.FinishedLabel);
  LinksApoio;
  WizardForm.BeveledLabel.Font.Color := $8C3A22;
  WizardForm.BeveledLabel.Font.Style := [fsBold];
  ExePage := CreateInputFilePage(wpWelcome, 'Localizar o jogo',
    'Selecione o executável de Binary Domain.',
    'Selecione o arquivo "' + GAMEEXE + '" que fica na pasta do jogo.' + #13#10 +
    'Na Steam: clique com o botão direito no jogo > Gerenciar > Ver arquivos locais.');
  ExePage.Add('Executável do jogo:', 'Binary Domain|' + GAMEEXE + '|Executáveis (*.exe)|*.exe', '.exe');
  Btn := TNewButton.Create(ExePage);
  Btn.Parent := ExePage.Surface;
  Btn.Caption := 'Busca automática';
  Btn.Width := ScaleX(140);
  Btn.Height := WizardForm.NextButton.Height;
  Btn.Top := ExePage.Edits[0].Top + ExePage.Edits[0].Height + ScaleY(12);
  Btn.Left := 0;
  Btn.OnClick := @BuscaClick;
  StatusLabel := TNewStaticText.Create(ExePage);
  StatusLabel.Parent := ExePage.Surface;
  StatusLabel.Top := Btn.Top + Btn.Height + ScaleY(10);
  StatusLabel.Left := 0;
  StatusLabel.Width := ExePage.SurfaceWidth;
  StatusLabel.AutoSize := False;
  StatusLabel.WordWrap := True;
  StatusLabel.Height := ScaleY(40);
  D := WizardForm.DirEdit.Text;          // /DIR= da linha de comando, ou o padrão (busca automática)
  if not JogoEm(D) then D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  Exe: String;
begin
  Result := True;
  if CurPageID = ExePage.ID then begin
    Exe := Trim(ExePage.Values[0]);
    if (Exe = '') or not FileExists(Exe) then begin
      MsgBox('Selecione o arquivo "' + GAMEEXE + '".', mbError, MB_OK);
      Result := False;
    end else if CompareText(ExtractFileName(Exe), GAMEEXE) <> 0 then begin
      MsgBox('O arquivo escolhido não é o "' + GAMEEXE + '".' + #13#10 +
             'Selecione o executável que fica na pasta do jogo.', mbError, MB_OK);
      Result := False;
    end else if not JogoEm(ExtractFileDir(Exe)) then begin
      MsgBox('Não encontrei os arquivos do jogo (2d.par e a pasta string_tbl) na pasta do executável escolhido.', mbError, MB_OK);
      Result := False;
    end else
      WizardForm.DirEdit.Text := ExtractFileDir(Exe);
  end;
end;

function Sha(F: String): String;
begin
  Result := '?';
  try
    if FileExists(F) then Result := Lowercase(GetSHA1OfFile(F));
  except
    Result := '?';
  end;
end;

function PodeGravar(F: String): Boolean;
var
  D: TFileStream;
begin
  Result := False;
  try
    D := TFileStream.Create(F, fmOpenReadWrite or fmShareExclusive);
    D.Free;
    Result := True;
  except
    Log('PodeGravar: ' + F + ': ' + GetExceptionMessage);
  end;
end;

function JogoFechado(G: String): Boolean;
var
  I: Integer;
begin
  InitLista;
  Result := PodeGravar(G + GAMEEXE);
  for I := 0 to GetArrayLength(Lista) - 1 do
    if Result then Result := PodeGravar(G + PASTA + Lista[I]);
end;

// guarda o original; aceita: arquivo original, ou tradução já instalada com o original guardado
function Guarda1(G, N, ShaOrig, ShaPT: String): Boolean;
var
  S: String;
begin
  S := Sha(G + PASTA + N);
  if S = ShaOrig then
    Result := (Sha(G + GUARDA + N) = ShaOrig) or
              (ForceDirectories(ExtractFileDir(G + GUARDA + N)) and CopyFile(G + PASTA + N, G + GUARDA + N, False) and (Sha(G + GUARDA + N) = ShaOrig))
  else
    Result := (Sha(G + GUARDA + N) = ShaOrig) and ((S = ShaPT) or (S = GetIniString('sha1', N, '-', G + MARCA)));
end;

// só devolve por cima de arquivo que é da tradução; um arquivo trocado por atualização da Steam fica como está
function Devolve1(G, N, ShaOrig, ShaPT: String; Sempre: Boolean): Boolean;
var
  S: String;
begin
  Result := True;
  S := Sha(G + PASTA + N);
  if S = ShaOrig then exit;
  if Sempre or (S = ShaPT) or (S = GetIniString('sha1', N, '-', G + MARCA)) then
    Result := (Sha(G + GUARDA + N) = ShaOrig) and CopyFile(G + GUARDA + N, G + PASTA + N, False) and (Sha(G + PASTA + N) = ShaOrig);
end;

function DevolveTudo(G: String; Sempre: Boolean): Boolean;
var
  I: Integer;
begin
  InitLista;
  Result := True;
  for I := 0 to GetArrayLength(Lista) - 1 do
    Result := Devolve1(G, Lista[I], ShaO[I], ShaP[I], Sempre) and Result;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  G, Ruim: String;
  I: Integer;
begin
  Result := '';
  G := AddBackslash(WizardDirValue);
  if not JogoFechado(G) then begin
    Result := 'Não consegui abrir os arquivos do jogo para gravar. Feche o jogo e tente de novo. Nada foi alterado.';
    exit;
  end;
  Ruim := '';
  InitLista;
  for I := 0 to GetArrayLength(Lista) - 1 do
    if (Ruim = '') and not Guarda1(G, Lista[I], ShaO[I], ShaP[I]) then Ruim := Lista[I];
  if Ruim <> '' then begin
    if not FileExists(G + MARCA) then DelTree(G + 'PTBR_Traducao', True, True, True);
    Result := 'O arquivo "' + ExtractFileName(Ruim) + '" não é da versão para a qual a tradução foi feita' +
              ' (o jogo pode ter sido atualizado ou ter outra modificação), ou falta espaço em disco.' + #13#10#13#10 +
              'Nada foi alterado. Na Steam, use "Verificar integridade dos arquivos" e execute o instalador de novo.' +
              ' Se o erro continuar, o jogo foi atualizado e a tradução precisa ser ajustada.';
    exit;
  end;
  Mexeu := True;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  G: String;
  I: Integer;
  Ok: Boolean;
begin
  if CurStep <> ssPostInstall then exit;
  G := ExpandConstant('{app}\');
  InitLista;
  Ok := True;
  for I := 0 to GetArrayLength(Lista) - 1 do
    if Ok then Ok := Sha(G + PASTA + Lista[I]) = ShaP[I];
  if not Ok then begin
    DevolveTudo(G, True);
    SuppressibleMsgBox('A tradução não foi gravada corretamente, e os arquivos do jogo voltaram ao original. Execute o instalador de novo.', mbError, MB_OK, IDOK);
    exit;
  end;
  for I := 0 to GetArrayLength(Lista) - 1 do
    SetIniString('sha1', Lista[I], ShaP[I], G + MARCA);
  Pronto := True;
end;

// a caixa do LEIAME cobria a faixa de créditos
procedure CurPageChanged(CurPageID: Integer);
begin
  if CurPageID = wpFinished then WizardForm.RunList.Height := ScaleY(24);
end;

// instalação cancelada ou interrompida no meio: volta ao original (se já havia tradução instalada, ela fica)
procedure DeinitializeSetup;
var
  G: String;
begin
  if not Mexeu or Pronto then exit;
  G := AddBackslash(WizardDirValue);
  if not FileExists(G + MARCA) then DevolveTudo(G, True);
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  G: String;
begin
  if CurUninstallStep <> usUninstall then exit;
  G := ExpandConstant('{app}\');
  while not (JogoFechado(G) and DevolveTudo(G, False)) do
    if SuppressibleMsgBox('Não foi possível restaurar os arquivos do jogo (talvez ele esteja aberto).' + #13#10#13#10 +
              'Feche o jogo e clique em OK para tentar de novo.', mbError, MB_OKCANCEL, IDCANCEL) <> IDOK then Abort;
end;
