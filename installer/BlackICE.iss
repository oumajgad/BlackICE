; ===========================================================================
; BlackICE installer.
;
; Replaces the self extracting archive and the ten step forum post. Everything
; installInstructions.txt used to ask the player to do by hand happens here:
;
;   old step 4    pick the base folder      - checked, and guessed where it can be
;   old step 5    extract, say yes to all   - just happens
;   old step 6    download Podcat's LAA exe - gone, the patch produces that exe
;   old step 7    run zDsafe_ExePatcher     - done here, with a backup
;   old steps 8-10 remove sprites in game   - done here, no game restart
;   optional      unpack dxvk.rar by hand   - a checkbox
;   redistributables                        - detected and installed
;
; Build with installer/buildInstaller.py, which stamps the version and calls
; ISCC. Do not compile this file directly: ModVersion has no default on purpose,
; so a hand compile fails loudly rather than shipping an unversioned mod.
; ===========================================================================

#ifndef ModVersion
  #error ModVersion is not set. Build with: python installer/buildInstaller.py <version>
#endif

#define ModName    "BlackICE"
#define ModFolder  "BlackICE " + ModVersion
#define Publisher  "BlackICE Team"
#define RepoRoot   ".."

[Setup]
; The doubled brace is Inno's escape for a literal '{', so this reaches the
; registry as {48024E7B-...}. Must never change once a version has shipped:
; it is the key Windows finds the installed mod under, and a new one would
; leave every existing install orphaned with its own entry.
;
; Test builds get their own AppId. They install per user (HKCU) while a release
; installs for all users (HKLM), so the two do NOT replace each other; sharing
; an AppId once left a dead test entry sitting in the apps list next to a real
; install, wearing the same identity and impossible to tell apart.
#ifdef FastBuild
AppId={{D0E6A293-8903-49EF-BE0A-6DB520BF36F3}
#else
AppId={{48024E7B-6F6B-4FAD-B5ED-9B421ED9DA9D}
#endif
AppName={#ModName}
AppVersion={#ModVersion}
AppVerName={#ModName} {#ModVersion}
AppPublisher={#Publisher}
VersionInfoVersion=1.0.0.0
VersionInfoDescription={#ModName} {#ModVersion} installer

; The mod lives inside the game folder, so the directory page picks the game
; rather than a fresh install location. DisableDirPage has to be set to no: its
; default is auto, which skips the page once an earlier install is found, and
; leaving that page is what checks the folder and looks for other versions.
DisableDirPage=no
DefaultDirName={code:GuessDefaultDir}
DirExistsWarning=no
AppendDefaultDirName=no
UsePreviousAppDir=yes

; Inno hardcodes the uninstaller's name as unins000.exe and offers no directive
; to change it - renaming it afterwards would stop Setup finding the previous
; install's log, which is how reinstalling merges versions. So it goes in a
; folder that names it instead of sitting loose in the game folder looking like
; it might be the game's own. The Start menu gets a plainly named icon for it,
; and the apps list entry is called "BlackICE <version>" either way.
UninstallFilesDir={app}\BlackICE uninstall

DefaultGroupName={#ModName}
AllowNoIcons=yes
OutputDir=output
OutputBaseFilename={#ModName} {#ModVersion} Setup
; Optional. Drop a BlackICE.ico into installer\assets and it gets used; without
; one the installer carries Inno's default icon rather than failing to build.
#if FileExists(AddBackslash(SourcePath) + "assets\BlackICE.ico")
SetupIconFile=assets\BlackICE.ico
#endif

; Writing into the game folder and installing runtimes both need elevation.
#ifdef FastBuild
; Test builds run unelevated so the wizard and the post install steps can be
; exercised against a scratch folder without a UAC prompt. Never shipped:
; buildInstaller.py --fast also leaves the payload uncompressed and says so.
PrivilegesRequired=lowest
#else
PrivilegesRequired=admin
#endif
ArchitecturesAllowed=x86compatible x64compatible

; 2.4 GB of mod files come down to roughly 800 MB like this, against 1.5 GB for
; the old deflate zip. Inno refuses to build a single file installer above
; ~2.1 GB, so buildInstaller.py checks the output size and says so if that ever
; starts getting close.
#ifdef FastBuild
; buildInstaller.py --fast: skip compression so wizard changes can be tried out
; in seconds instead of waiting on LZMA2 over the 2 GB gfx tree.
Compression=none
SolidCompression=no
#else
Compression=lzma2/max
SolidCompression=yes
LZMANumBlockThreads=4
InternalCompressLevel=max
#endif

WizardStyle=modern
DisableWelcomePage=no
DisableProgramGroupPage=yes
ShowLanguageDialog=no
#ifdef FastBuild
UninstallDisplayName={#ModName} {#ModVersion} (TEST BUILD - not a release)
#else
UninstallDisplayName={#ModName} {#ModVersion}
#endif
UninstallDisplayIcon={app}\hoi3_tfh.exe

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Messages]
; The finished page's text, with the antivirus line added. inc\antivirus.iss
; has why; the system check page carries the full path.
FinishedLabel=Setup has finished installing [name] on your computer. The mod may be launched by selecting the installed shortcuts.%n%nIf your antivirus program blocks the game or removes BiceLib.dll, add an exception for the mod folder, tfh\mod\{#ModFolder}.
FinishedLabelNoIcons=Setup has finished installing [name] on your computer.%n%nIf your antivirus program blocks the game or removes BiceLib.dll, add an exception for the mod folder, tfh\mod\{#ModFolder}.

[Types]
Name: "full";   Description: "Recommended - everything the mod needs"
Name: "custom"; Description: "Custom"; Flags: iscustom

[Components]
Name: "mod";      Description: "{#ModName} {#ModVersion} game files"; Types: full custom; Flags: fixed
Name: "runtimes"; Description: "Missing Microsoft runtimes (C++, DirectX, .NET)"; Types: full custom
Name: "dxvk";     Description: "DXVK - lower memory use, needs a Vulkan 1.3 GPU"; Types: custom
; Needs two edits afterwards to actually switch on - fullScreen=no in the mod's
; settings.txt, and borderless=1 in v2winfix.ini - so the description says so
; rather than leaving people with a file that appears to do nothing.
Name: "border";   Description: "Borderless window (needs settings.txt edited afterwards - see the readme it installs)"; Types: custom

[Tasks]
Name: "patchexe";  Description: "Patch hoi3_tfh.exe so the game can use 4 GB of memory"; GroupDescription: "Fixes applied to the game:"
Name: "sprites";   Description: "Move the unused 3D unit sprites aside (frees ~300 MB)"; GroupDescription: "Fixes applied to the game:"
Name: "crashdumps"; Description: "Let Windows keep a crash dump if the game crashes (up to 5, in %LOCALAPPDATA%\CrashDumps)"; GroupDescription: "Crash reporting:"
; Ticked by default. Unticked, the dumps are mini dumps (~40 MB each), which say where the
; game crashed but rarely why. inc\crashdumps.iss has the sizes.
Name: "crashdumps\full"; Description: "Full memory dumps - what we need to explain a crash. Up to 4 GB each, so up to ~20 GB of disk for the 5 kept, used only when the game crashes"; GroupDescription: "Crash reporting:"
Name: "desktop";   Description: "Create desktop shortcuts that launch {#ModName} directly"; GroupDescription: "Shortcuts:"
Name: "startmenu"; Description: "Create a Start menu entry"; GroupDescription: "Shortcuts:"

[Files]
; --- the mod itself -------------------------------------------------------
; Every folder in releaseCommon.MOD_FOLDERS. recursesubdirs picks up the tree;
; createallsubdirs keeps folders that exist but hold nothing.
Source: "{#RepoRoot}\battleplans\*";  DestDir: "{app}\tfh\mod\{#ModFolder}\battleplans";  Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\cgm\*";          DestDir: "{app}\tfh\mod\{#ModFolder}\cgm";          Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\common\*";       DestDir: "{app}\tfh\mod\{#ModFolder}\common";       Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\decisions\*";    DestDir: "{app}\tfh\mod\{#ModFolder}\decisions";    Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\events\*";       DestDir: "{app}\tfh\mod\{#ModFolder}\events";       Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\history\*";      DestDir: "{app}\tfh\mod\{#ModFolder}\history";      Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\localisation\*"; DestDir: "{app}\tfh\mod\{#ModFolder}\localisation"; Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\map\*";          DestDir: "{app}\tfh\mod\{#ModFolder}\map";          Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\interface\*";    DestDir: "{app}\tfh\mod\{#ModFolder}\interface";    Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\music\*";        DestDir: "{app}\tfh\mod\{#ModFolder}\music";        Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\script\*";       DestDir: "{app}\tfh\mod\{#ModFolder}\script";       Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\sound\*";        DestDir: "{app}\tfh\mod\{#ModFolder}\sound";        Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\technologies\*"; DestDir: "{app}\tfh\mod\{#ModFolder}\technologies"; Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\units\*";        DestDir: "{app}\tfh\mod\{#ModFolder}\units";        Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\gfx\*";          DestDir: "{app}\tfh\mod\{#ModFolder}\gfx";          Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion

; The .mod file the launcher reads. Generated by buildInstaller.py.
Source: "staging\{#ModFolder}.mod"; DestDir: "{app}\tfh\mod"; Components: mod; Flags: ignoreversion

; Utility resources and the statistics tool, as zipperRelease.py placed them.
Source: "{#RepoRoot}\tools\wxWidget\projects\tfh\mod\BlackICE-utility-resources\*"; DestDir: "{app}\tfh\mod\{#ModFolder}\utility"; Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\tools\visualizeStatistics\visualizeStatisticCLI.exe";          DestDir: "{app}\tfh\mod\{#ModFolder}\stats";   Components: mod; Flags: ignoreversion

; The Lua the game loads out of the base folder, not the mod folder.
Source: "{#RepoRoot}\DaveStuff\luabinaries\lua5.1.dll"; DestDir: "{app}"; Components: mod; Flags: ignoreversion

; --- the OpenHOI3 engine and its launcher ----------------------------------
; The engine this version of the mod is made for, and the launcher that starts
; it, both inside the mod's own folder: every version of the mod brings its own,
; so a newer launcher never has to start an older version's engine. Fetched by
; fetchEngine.py into installer\openhoi; the .mod names the engine's version
; (releaseCommon.ENGINE_VERSION for a release; for a test build the version of
; the engine's newest build, which is what is unpacked). The launcher takes the engine folder beside
; its own as its own engine, so this one copy also plays the base game.
;
; Part of the mod component, not one of its own: the engine is a core part of a
; release. It is a 64 bit program where the game is 32 bit, so on a 32 bit
; Windows these are left out and the mod is installed for the original alone -
; the system check page says so.
;
; WithEngine is passed by buildInstaller.py; without it (--no-engine) the
; installer is for the original game alone.
#ifdef WithEngine
Source: "openhoi\engine\*";   DestDir: "{app}\tfh\mod\{#ModFolder}\engine";   Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion; Check: IsWin64
Source: "openhoi\launcher\*"; DestDir: "{app}\tfh\mod\{#ModFolder}\launcher"; Components: mod; Flags: recursesubdirs createallsubdirs ignoreversion; Check: IsWin64
#endif

; --- optional extras ------------------------------------------------------
; Unpacked at build time, so nobody has to find "extract here" in a context menu.
; uninsneveruninstall: Inno must NOT delete these on uninstall. Both are worth
; keeping even without the mod - DXVK and the borderless fix help plain HoI3
; just as much - so the uninstaller asks rather than taking them away. Their
; removal is handled in extras.iss instead.
Source: "staging\dxvk\*";       DestDir: "{app}"; Components: dxvk;   Flags: ignoreversion uninsneveruninstall
Source: "staging\borderless\*"; DestDir: "{app}"; Components: border; Flags: ignoreversion uninsneveruninstall

; --- runtimes -------------------------------------------------------------
; Extracted to {tmp} only when that component is selected, and deleted after.
Source: "redist\*"; DestDir: "{tmp}\redist"; Components: runtimes; Flags: recursesubdirs createallsubdirs deleteafterinstall skipifsourcedoesntexist

[Icons]
; -mod= launches straight into BlackICE, which skips the launcher entirely and
; with it the "pick the mod in the launcher" step and the .NET dependency.
;
; The mod path must NOT be quoted, even though it contains spaces. This is the
; form the game's own launcher uses, read off a running hoi3_tfh.exe:
;     "hoi3_tfh.exe"  -mod=mod/BlackICE 1.0.0.mod
; Quoting it the way a command line normally would stops the game finding the
; mod. The path is relative to tfh\, while WorkingDir is the base folder.
;
; With the engine there are two ways to play one install of the mod, so there
; are two shortcuts and each says which it is. The OpenHOI3 one starts the
; launcher the mod ships, told which game folder and which mod: it comes up with
; this version ticked and Play starts it on the engine beside it. Unlike the
; original's, these values ARE quoted - they are the launcher's own switches.
#ifdef WithEngine
  #define OriginalSuffix " (original game)"
  #define OpenHoiLauncher "{app}\tfh\mod\" + ModFolder + "\launcher\OpenHOI3.Launcher.exe"
  ; Single quoted for the preprocessor, so that the doubled quotes reach the
  ; Parameters value as they are - where a doubled quote is one quote.
  #define OpenHoiParameters '--install=""{app}"" --mod=""mod/' + ModFolder + '.mod""'
Name: "{group}\{#ModName} {#ModVersion} (OpenHOI3)"; Filename: "{#OpenHoiLauncher}"; Parameters: "{#OpenHoiParameters}"; WorkingDir: "{app}\tfh\mod\{#ModFolder}\launcher"; Tasks: startmenu; Check: IsWin64
Name: "{autodesktop}\{#ModName} {#ModVersion} (OpenHOI3)"; Filename: "{#OpenHoiLauncher}"; Parameters: "{#OpenHoiParameters}"; WorkingDir: "{app}\tfh\mod\{#ModFolder}\launcher"; Tasks: desktop; Check: IsWin64
#else
  #define OriginalSuffix ""
#endif
Name: "{group}\{#ModName} {#ModVersion}{#OriginalSuffix}"; Filename: "{app}\hoi3_tfh.exe"; Parameters: "-mod=mod/{#ModFolder}.mod"; WorkingDir: "{app}"; Tasks: startmenu
Name: "{group}\Hearts of Iron 3 launcher"; Filename: "{app}\launcher.exe"; WorkingDir: "{app}"; Tasks: startmenu
Name: "{group}\Uninstall {#ModName}"; Filename: "{uninstallexe}"; Tasks: startmenu
Name: "{autodesktop}\{#ModName} {#ModVersion}{#OriginalSuffix}"; Filename: "{app}\hoi3_tfh.exe"; Parameters: "-mod=mod/{#ModFolder}.mod"; WorkingDir: "{app}"; Tasks: desktop

[Run]
#ifdef WithEngine
Filename: "{#OpenHoiLauncher}"; Parameters: "{#OpenHoiParameters}"; WorkingDir: "{app}\tfh\mod\{#ModFolder}\launcher"; Description: "Launch {#ModName} {#ModVersion} on OpenHOI3 now"; Flags: nowait postinstall skipifsilent unchecked; Check: IsWin64
#endif
Filename: "{app}\hoi3_tfh.exe"; Parameters: "-mod=mod/{#ModFolder}.mod"; WorkingDir: "{app}"; Description: "Launch {#ModName} {#ModVersion}{#OriginalSuffix} now"; Flags: nowait postinstall skipifsilent unchecked

[UninstallDelete]
; The mod tree, plus what the game writes into it while running.
Type: filesandordirs; Name: "{app}\tfh\mod\{#ModFolder}"
Type: files;          Name: "{app}\tfh\mod\{#ModFolder}.mod"

#include "inc\bytes.iss"
#include "inc\gamefolder.iss"
#include "inc\basefiles.iss"
#include "inc\exepatch.iss"
#include "inc\sprites.iss"
#include "inc\extras.iss"
#include "inc\crashdumps.iss"
#include "inc\oldversions.iss"
#include "inc\uninstallpick.iss"
#include "inc\redist.iss"
#include "inc\antivirus.iss"

[Code]

var
  CheckPage: TOutputMsgMemoWizardPage;
  OldVersionPage: TInputOptionWizardPage;
  SteamWarned: Boolean;
  Summary: String;

function GuessDefaultDir(Param: String): String;
begin
  Result := GuessGameFolder();
  if Result = '' then
    Result := 'C:\Hearts of Iron 3';
end;

procedure InitializeWizard();
begin
  SteamWarned := False;

  // Only shown when another version is actually there; the checkboxes are
  // added once the game folder is known. See ScanOldVersions.
  OldVersionPage := CreateInputOptionPage(wpSelectTasks,
    'Other versions found', 'Tick the versions you no longer want',
    'These other BlackICE versions are in the game folder. A ticked one is '
    + 'deleted, with any changes you made to its files. The rest are kept.' + #13#10 + #13#10
    + 'Your saved games are not touched. They are not kept in the game folder '
    + 'at all, but in Documents\Paradox Interactive\Hearts of Iron III\, one '
    + 'folder per version, so you can reinstall a version later and carry on.',
    False, False);

  // A read only page rather than a set of checkboxes: it reports, the install
  // acts. Filled in on the fly because it depends on the folder just chosen.
  CheckPage := CreateOutputMsgMemoPage(OldVersionPage.ID,
    'System check', 'What this installer found on your machine',
    'This is what the game and the mod need, and what is already here. ' +
    'Anything missing is installed for you when you continue.',
    '');
end;

function ShouldSkipPage(PageID: Integer): Boolean;
begin
  Result := (PageID = OldVersionPage.ID) and (OldVersionCount = 0);
end;

procedure CurPageChanged(CurPageID: Integer);
var
  Report: String;
  Files: Integer;
  Bytes: Int64;
begin
  if CurPageID <> CheckPage.ID then
    Exit;

  Report := 'Game folder' + #13#10;
  Report := Report + '   ' + WizardDirValue + #13#10 + #13#10;

  Report := Report + 'hoi3_tfh.exe' + #13#10;
  Report := Report + '   ' + DescribeExe(AddBackslash(WizardDirValue) + 'hoi3_tfh.exe') + #13#10 + #13#10;

  CountSprites(WizardDirValue, Files, Bytes);
  Report := Report + '3D unit sprites' + #13#10;
  if Files = 0 then
    Report := Report + '   already moved aside' + #13#10 + #13#10
  else
    Report := Report + Format('   %d files, %d MB that the mod never draws', [Files, Bytes div 1048576]) + #13#10 + #13#10;

  Report := Report + 'Windows crash dumps' + #13#10;
  Report := Report + '   ' + DescribeCrashDumps() + #13#10 + #13#10;

  Report := Report + 'Antivirus' + #13#10;
  Report := Report + DescribeAntivirus(WizardDirValue, '{#ModFolder}') + #13#10;

#ifdef WithEngine
  Report := Report + 'OpenHOI3 engine' + #13#10;
  if IsWin64 then
    Report := Report + '   {#EngineVersion}, with its launcher, in the mod''s own folder' + #13#10 + #13#10
  else
    Report := Report + '   left out: it needs a 64 bit Windows, and this one is 32 bit.' + #13#10 +
              '   The mod is installed for the original game alone.' + #13#10 + #13#10;
#endif

  Report := Report + 'Runtimes' + #13#10;
  Report := Report + RuntimeReport();

  if MissingRuntimeCount() > 0 then
  begin
    Report := Report + #13#10;
    if WizardIsComponentSelected('runtimes') then
      Report := Report + 'The missing ones are installed when you press Install.' + #13#10
    else
      Report := Report + 'You cleared the runtimes component, so these are left alone.' + #13#10 +
                'If the game does not start, that is the first thing to look at.' + #13#10;
  end;

  CheckPage.RichEditViewer.Text := Report;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  Problem: String;
  Index: Integer;
begin
  Result := True;
  if CurPageID <> wpSelectDir then
    Exit;

  Problem := GameFolderProblem(WizardDirValue);
  if Problem <> '' then
  begin
    MsgBox(Problem, mbError, MB_OK);
    Result := False;
    Exit;
  end;

  // Scanning walks the old mod trees to size them, so it happens once here
  // rather than every time the page is shown.
  ScanOldVersions(WizardDirValue, '{#ModFolder}');
  OldVersionPage.CheckListBox.Items.Clear();
  for Index := 0 to OldVersionCount - 1 do
  begin
    OldVersionPage.Add(OldVersionCaption(Index));
    // Unticked: nothing is deleted that the player did not ask for.
    OldVersionPage.Values[Index] := False;
  end;

  if IsSteamFolder(WizardDirValue) and not SteamWarned then
  begin
    SteamWarned := True;
    if MsgBox('This is a Steam copy of the game.' + #13#10 + #13#10 +
              'BlackICE patches hoi3_tfh.exe. Steam replaces files it owns whenever ' +
              'it verifies the install, which would undo that patch and, with it, the ' +
              '4 GB memory fix.' + #13#10 + #13#10 +
              'It will work now. If the game later becomes unstable again, move the ' +
              'game folder out of Steam and install here once more.' + #13#10 + #13#10 +
              'Continue with this folder?',
              mbConfirmation, MB_YESNO) = IDNO then
      Result := False;
  end;
end;

{ The custom steps, run after the files are in place. }
procedure CurStepChanged(CurStep: TSetupStep);
var
  Message: String;
  Index, Removed: Integer;
  Reclaimed: Int64;
begin
  if CurStep = ssInstall then
  begin
    // Before any file is copied: the game ships its own lua5.1.dll and the mod
    // replaces it, so the original has to be set aside while it is still there.
    BackupBaseFiles(WizardDirValue);
    Exit;
  end;

  if CurStep <> ssPostInstall then
    Exit;

  Summary := '';

  if WizardIsComponentSelected('runtimes') then
  begin
    WizardForm.StatusLabel.Caption := 'Checking Microsoft runtimes...';
    Summary := Summary + 'Runtimes' + #13#10 + InstallMissingRuntimes() + #13#10;
  end;

  if WizardIsTaskSelected('patchexe') then
  begin
    WizardForm.StatusLabel.Caption := 'Patching hoi3_tfh.exe...';
    Message := '';
    ApplyLargeAddressAware(WizardDirValue, Message);
    Summary := Summary + 'Memory patch' + #13#10 + '  ' + Message + #13#10 + #13#10;
  end;

  if WizardIsTaskSelected('sprites') then
  begin
    WizardForm.StatusLabel.Caption := 'Moving the 3D unit sprites aside...';
    Message := '';
    MoveSpritesAside(WizardDirValue, Message);
    Summary := Summary + 'Unit sprites' + #13#10 + '  ' + Message + #13#10 + #13#10;
  end;

  if WizardIsTaskSelected('crashdumps') then
  begin
    WizardForm.StatusLabel.Caption := 'Switching on Windows crash dumps...';
    Message := '';
    EnableCrashDumps(WizardIsTaskSelected('crashdumps\full'), Message);
    Summary := Summary + 'Crash dumps' + #13#10 + '  ' + Message + #13#10 + #13#10;
  end;

  // Last, so that a failed install never costs anyone the version they had.
  Removed := 0;
  Reclaimed := 0;
  for Index := 0 to OldVersionCount - 1 do
  begin
    if not OldVersionPage.Values[Index] then
      Continue;
    WizardForm.StatusLabel.Caption := 'Removing ' + OldVersionFolder[Index] + '...';
    if RemoveOldVersion(WizardDirValue, OldVersionFolder[Index]) then
    begin
      Removed := Removed + 1;
      Reclaimed := Reclaimed + OldVersionBytes[Index];
    end;
  end;
  if Removed > 0 then
    Summary := Summary + 'Other versions' + #13#10 +
               Format('  Removed %d, freeing %s.', [Removed, DescribeSize(Reclaimed)]) + #13#10 + #13#10;

  // Every time, not only after a removal here: it also clears the shortcuts of
  // versions removed before the installer knew to take them (oldversions.iss).
  RemoveStaleShortcuts(WizardDirValue);

  // At the very end, so an antivirus that scans the new files has had all the
  // steps above to act before we look.
  WizardForm.StatusLabel.Caption := 'Checking BiceLib.dll...';
  if not CheckBiceLibPresent(WizardDirValue, '{#ModFolder}') then
    Summary := Summary + 'BiceLib.dll' + #13#10 + '  Missing after the install - removed by an antivirus program?' + #13#10 + #13#10;

  Log('Summary:' + #13#10 + Summary);
end;

{ Shown on the last page, so a failure is read rather than scrolled past. }
function UpdateReadyMemo(Space, NewLine, MemoUserInfo, MemoDirInfo, MemoTypeInfo,
  MemoComponentsInfo, MemoGroupInfo, MemoTasksInfo: String): String;
var
  Index: Integer;
  Removals: String;
begin
  Result := 'Game folder:' + NewLine + Space + WizardDirValue + NewLine + NewLine;
  if MemoComponentsInfo <> '' then
    Result := Result + MemoComponentsInfo + NewLine;
  if MemoTasksInfo <> '' then
    Result := Result + MemoTasksInfo + NewLine;
  Result := Result + NewLine + 'The mod goes into:' + NewLine +
            Space + 'tfh\mod\{#ModFolder}' + NewLine;

  Removals := '';
  for Index := 0 to OldVersionCount - 1 do
    if OldVersionPage.Values[Index] then
      Removals := Removals + Space + OldVersionCaption(Index) + NewLine;
  if Removals <> '' then
    Result := Result + NewLine + 'Other versions that will be deleted:' + NewLine + Removals;
end;

procedure DeinitializeSetup();
begin
  // Nothing to clean up: deleteafterinstall handles the runtime payload.
end;

{ ----------------------------- uninstall ------------------------------- }

function InitializeUninstall(): Boolean;
begin
  // A silent uninstall takes the whole lot, as a silent run should: no dialog
  // to answer and no half state to be surprised by later.
  if UninstallSilent() then
  begin
    Result := True;
    Exit;
  end;

  // Returns False when the player cancelled, or when they picked a subset -
  // in which case those versions are already gone and BlackICE stays installed.
  Result := ChooseVersionsToRemove(ExpandConstant('{app}'));
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  GameDir: String;
begin
  // usPostUninstall, not usUninstall: Inno deletes the files it installed
  // between the two, and lua5.1.dll is one of them. Restoring earlier would put
  // the game's original back only for Inno to delete it a moment later.
  if CurUninstallStep <> usPostUninstall then
    Exit;

  GameDir := ExpandConstant('{app}');

  // /SUPPRESSMSGBOXES only silences Inno's own prompts, not a MsgBox called
  // from code, so without this guard a "silent" uninstall would stop dead and
  // wait for a click. Silent means silent: do the complete job, which is to
  // leave the game as it was found.
  if UninstallSilent() then
  begin
    Log('Uninstall: silent, so everything is undone without asking');
    RestoreSprites(GameDir);
    RestoreStockExe(GameDir);
    RestoreBaseFiles(GameDir);
    DisableCrashDumps();
    RemoveExtras(GameDir);
    Exit;
  end;

  if MsgBox('Put the game back the way it was before BlackICE?' + #13#10 + #13#10 +
            'This restores:' + #13#10 +
            '   - the original hoi3_tfh.exe (undoing the 4 GB patch)' + #13#10 +
            '   - the 3D unit sprites in gfx\anims' + #13#10 +
            '   - the game''s own lua5.1.dll' + #13#10 +
            '   - the Windows crash dump setting, if this installer switched it on' + #13#10 + #13#10 +
            'Choose No to leave all of that as it is and only remove the mod files.',
            mbConfirmation, MB_YESNO) = IDYES then
  begin
    RestoreSprites(GameDir);
    RestoreStockExe(GameDir);
    RestoreBaseFiles(GameDir);
    DisableCrashDumps();
  end;

  // Asked separately, and only when they are actually there. These are not
  // really part of the mod: they work just as well on plain HoI3, so removing
  // BlackICE is no reason to assume they are unwanted.
  if ExtrasInstalled(GameDir) then
  begin
    if MsgBox('Remove these as well?' + #13#10 + #13#10 +
              DescribeExtras(GameDir) + #13#10 +
              'They are not part of the mod and keep working without it - DXVK ' +
              'lowers memory use in plain Hearts of Iron 3 too, and the borderless ' +
              'fix is a general windowed mode fix.' + #13#10 + #13#10 +
              'Choose No to keep them.',
              mbConfirmation, MB_YESNO) = IDYES then
      RemoveExtras(GameDir)
    else
      Log('Uninstall: DXVK / borderless kept at the player''s request');
  end;
end;
