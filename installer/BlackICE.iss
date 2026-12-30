; ===========================================================================
; BlackICE installer.
;
; Puts the mod and the OpenHOI3 engine it is played on into the game's folder,
; with shortcuts that start it, and offers to remove other versions. Nothing of
; the original game is changed: OpenHOI3 only reads the install.
;
; Build with installer/buildInstaller.py, which stamps the version and calls
; ISCC. Do not compile this file directly: ModVersion has no default on purpose,
; so a hand compile fails loudly rather than shipping an unversioned mod.
; ===========================================================================

#ifndef ModVersion
  #error ModVersion is not set. Build with: python installer/buildInstaller.py <version>
#endif
#ifndef EngineVersion
  #error EngineVersion is not set. Build with: python installer/buildInstaller.py <version>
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

; Writing into the game folder needs elevation.
#ifdef FastBuild
; Test builds run unelevated so the wizard and the post install steps can be
; exercised against a scratch folder without a UAC prompt. Never shipped:
; buildInstaller.py --fast also leaves the payload uncompressed and says so.
PrivilegesRequired=lowest
#else
PrivilegesRequired=admin
#endif
; The engine is a 64 bit program, and what it is built on (.NET 8) wants this
; Windows 10 or later. It brings everything else it needs with it.
;
; Setup itself stays in 32 bit mode - no ArchitecturesInstallIn64BitMode: that
; would move the uninstall entry to the other registry view, and an install made
; by an earlier installer would no longer be found.
ArchitecturesAllowed=x64compatible
MinVersion=10.0.14393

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

[Tasks]
Name: "desktop";   Description: "Create a desktop shortcut that starts {#ModName}"; GroupDescription: "Shortcuts:"
Name: "startmenu"; Description: "Create a Start menu entry"; GroupDescription: "Shortcuts:"

[InstallDelete]
; What an earlier installer left of this same version: the original game's
; shortcuts and files. Only a version installed again has any - a test build.
Type: files;          Name: "{group}\{#ModName} {#ModVersion} (original game).lnk"
Type: files;          Name: "{autodesktop}\{#ModName} {#ModVersion} (original game).lnk"
Type: files;          Name: "{app}\tfh\mod\{#ModFolder}\script\*.dll"
Type: filesandordirs; Name: "{app}\tfh\mod\{#ModFolder}\utility"

; The rolling build, releaseCommon.LATEST_VERSION, is installed over itself again
; and again. A file the mod no longer has would stay and still be read - an event
; file that was renamed, and with it every event twice - so its folders are
; emptied first. Not stats: the player's own statistics are in it. No other
; version does this, least of all "GitHub", which may be somebody's working copy.
#if ModVersion == "latest"
#define LatestFolder "{app}\tfh\mod\" + ModFolder
Type: filesandordirs; Name: "{#LatestFolder}\battleplans"
Type: filesandordirs; Name: "{#LatestFolder}\cgm"
Type: filesandordirs; Name: "{#LatestFolder}\common"
Type: filesandordirs; Name: "{#LatestFolder}\decisions"
Type: filesandordirs; Name: "{#LatestFolder}\events"
Type: filesandordirs; Name: "{#LatestFolder}\history"
Type: filesandordirs; Name: "{#LatestFolder}\localisation"
Type: filesandordirs; Name: "{#LatestFolder}\map"
Type: filesandordirs; Name: "{#LatestFolder}\interface"
Type: filesandordirs; Name: "{#LatestFolder}\music"
Type: filesandordirs; Name: "{#LatestFolder}\script"
Type: filesandordirs; Name: "{#LatestFolder}\sound"
Type: filesandordirs; Name: "{#LatestFolder}\technologies"
Type: filesandordirs; Name: "{#LatestFolder}\units"
Type: filesandordirs; Name: "{#LatestFolder}\gfx"
Type: filesandordirs; Name: "{#LatestFolder}\engine"
Type: filesandordirs; Name: "{#LatestFolder}\launcher"
#endif

[Files]
; --- the mod itself -------------------------------------------------------
; Every folder in releaseCommon.MOD_FOLDERS. recursesubdirs picks up the tree;
; createallsubdirs keeps folders that exist but hold nothing. The DLLs in script
; are left out: BiceLib, lfs and wx are 32 bit and the original game's alone.
Source: "{#RepoRoot}\battleplans\*";  DestDir: "{app}\tfh\mod\{#ModFolder}\battleplans";  Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\cgm\*";          DestDir: "{app}\tfh\mod\{#ModFolder}\cgm";          Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\common\*";       DestDir: "{app}\tfh\mod\{#ModFolder}\common";       Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\decisions\*";    DestDir: "{app}\tfh\mod\{#ModFolder}\decisions";    Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\events\*";       DestDir: "{app}\tfh\mod\{#ModFolder}\events";       Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\history\*";      DestDir: "{app}\tfh\mod\{#ModFolder}\history";      Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\localisation\*"; DestDir: "{app}\tfh\mod\{#ModFolder}\localisation"; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\map\*";          DestDir: "{app}\tfh\mod\{#ModFolder}\map";          Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\interface\*";    DestDir: "{app}\tfh\mod\{#ModFolder}\interface";    Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\music\*";        DestDir: "{app}\tfh\mod\{#ModFolder}\music";        Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\script\*";       DestDir: "{app}\tfh\mod\{#ModFolder}\script";       Excludes: "*.dll"; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\sound\*";        DestDir: "{app}\tfh\mod\{#ModFolder}\sound";        Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\technologies\*"; DestDir: "{app}\tfh\mod\{#ModFolder}\technologies"; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\units\*";        DestDir: "{app}\tfh\mod\{#ModFolder}\units";        Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#RepoRoot}\gfx\*";          DestDir: "{app}\tfh\mod\{#ModFolder}\gfx";          Flags: recursesubdirs createallsubdirs ignoreversion

; The .mod file the launcher reads. Generated by buildInstaller.py.
Source: "staging\{#ModFolder}.mod"; DestDir: "{app}\tfh\mod"; Flags: ignoreversion

; The plotting tool: it reads the files the Statistics page writes out.
Source: "{#RepoRoot}\tools\visualizeStatistics\visualizeStatisticCLI.exe"; DestDir: "{app}\tfh\mod\{#ModFolder}\stats"; Flags: ignoreversion

; --- the OpenHOI3 engine and its launcher ----------------------------------
; The engine this version of the mod is made for, and the launcher that starts
; it, both inside the mod's own folder: every version of the mod brings its own,
; so a newer launcher never has to start an older version's engine. Fetched by
; fetchEngine.py into installer\openhoi; the .mod names the engine's version
; (releaseCommon.ENGINE_VERSION for a release; for a test build the version of
; the engine's newest build, which is what is unpacked). The launcher takes the engine folder beside
; its own as its own engine, so this one copy also plays the base game.
;
; A core part of a release, so there is no installer without it.
Source: "openhoi\engine\*";   DestDir: "{app}\tfh\mod\{#ModFolder}\engine";   Flags: recursesubdirs createallsubdirs ignoreversion
Source: "openhoi\launcher\*"; DestDir: "{app}\tfh\mod\{#ModFolder}\launcher"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
; Starts the launcher the mod ships, told which game folder and which mod: it
; comes up with this version ticked and Play starts it on the engine beside it.
; The name says OpenHOI3 still, so that it is not taken for a shortcut of an
; earlier version that started the original game.
#define OpenHoiLauncher "{app}\tfh\mod\" + ModFolder + "\launcher\OpenHOI3.Launcher.exe"
; Single quoted for the preprocessor, so that the doubled quotes reach the
; Parameters value as they are - where a doubled quote is one quote.
#define OpenHoiParameters '--install=""{app}"" --mod=""mod/' + ModFolder + '.mod""'
Name: "{group}\{#ModName} {#ModVersion} (OpenHOI3)"; Filename: "{#OpenHoiLauncher}"; Parameters: "{#OpenHoiParameters}"; WorkingDir: "{app}\tfh\mod\{#ModFolder}\launcher"; Tasks: startmenu
Name: "{autodesktop}\{#ModName} {#ModVersion} (OpenHOI3)"; Filename: "{#OpenHoiLauncher}"; Parameters: "{#OpenHoiParameters}"; WorkingDir: "{app}\tfh\mod\{#ModFolder}\launcher"; Tasks: desktop
Name: "{group}\Uninstall {#ModName}"; Filename: "{uninstallexe}"; Tasks: startmenu

[Run]
Filename: "{#OpenHoiLauncher}"; Parameters: "{#OpenHoiParameters}"; WorkingDir: "{app}\tfh\mod\{#ModFolder}\launcher"; Description: "Launch {#ModName} {#ModVersion} now"; Flags: nowait postinstall skipifsilent unchecked

[UninstallDelete]
; The mod tree, plus what is written into it while playing.
Type: filesandordirs; Name: "{app}\tfh\mod\{#ModFolder}"
Type: files;          Name: "{app}\tfh\mod\{#ModFolder}.mod"

#include "inc\gamefolder.iss"
#include "inc\originalgame.iss"
#include "inc\oldversions.iss"
#include "inc\uninstallpick.iss"

[Code]

var
  OldVersionPage: TInputOptionWizardPage;

function GuessDefaultDir(Param: String): String;
begin
  Result := GuessGameFolder();
  if Result = '' then
    Result := 'C:\Hearts of Iron 3';
end;

procedure InitializeWizard();
begin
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
end;

function ShouldSkipPage(PageID: Integer): Boolean;
begin
  Result := (PageID = OldVersionPage.ID) and (OldVersionCount = 0);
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
end;

{ The custom steps, run after the files are in place. }
procedure CurStepChanged(CurStep: TSetupStep);
var
  Index, Removed: Integer;
  Reclaimed: Int64;
begin
  if CurStep <> ssPostInstall then
    Exit;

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
    Log(Format('Other versions: removed %d, freeing %s', [Removed, DescribeSize(Reclaimed)]));

  // Every time, not only after a removal here: it also clears the shortcuts of
  // versions removed before the installer knew to take them (oldversions.iss).
  RemoveStaleShortcuts(WizardDirValue);
end;

{ What the page before the install lists. }
function UpdateReadyMemo(Space, NewLine, MemoUserInfo, MemoDirInfo, MemoTypeInfo,
  MemoComponentsInfo, MemoGroupInfo, MemoTasksInfo: String): String;
var
  Index: Integer;
  Removals: String;
begin
  Result := 'Game folder:' + NewLine + Space + WizardDirValue + NewLine + NewLine;
  if MemoTasksInfo <> '' then
    Result := Result + MemoTasksInfo + NewLine;
  Result := Result + NewLine + 'The mod goes into:' + NewLine +
            Space + 'tfh\mod\{#ModFolder}' + NewLine + NewLine +
            'Played on OpenHOI3, which goes there with it:' + NewLine +
            Space + '{#EngineVersion}' + NewLine;

  Removals := '';
  for Index := 0 to OldVersionCount - 1 do
    if OldVersionPage.Values[Index] then
      Removals := Removals + Space + OldVersionCaption(Index) + NewLine;
  if Removals <> '' then
    Result := Result + NewLine + 'Other versions that will be deleted:' + NewLine + Removals;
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
  // between the two, and an earlier version's lua5.1.dll may be one of them.
  // Restoring the game's own any sooner would only have it deleted again.
  if CurUninstallStep <> usPostUninstall then
    Exit;

  GameDir := ExpandConstant('{app}');

  // /SUPPRESSMSGBOXES only silences Inno's own prompts, not a MsgBox called
  // from code, so without this guard a "silent" uninstall would stop dead and
  // wait for a click. Silent means silent: do the complete job, which is to
  // leave the game as it was found.
  if UninstallSilent() then
  begin
    if OriginalGameChanged(GameDir) then
    begin
      Log('Uninstall: silent, so everything is undone without asking');
      RestoreOriginalGame(GameDir);
      RemoveExtras(GameDir);
    end;
    Exit;
  end;

  // Only where an earlier version of BlackICE changed the game: this one does not.
  if OriginalGameChanged(GameDir) then
  begin
    if MsgBox('Put the original game back the way it was before BlackICE?' + #13#10 + #13#10 +
              'An earlier version of BlackICE changed it. This restores, where changed:' + #13#10 +
              '   - the original hoi3_tfh.exe (undoing the 4 GB patch)' + #13#10 +
              '   - the 3D unit sprites in gfx\anims' + #13#10 +
              '   - the game''s own lua5.1.dll' + #13#10 +
              '   - the Windows crash dump setting' + #13#10 + #13#10 +
              'Choose No to leave all of that as it is and only remove the mod files.',
              mbConfirmation, MB_YESNO) = IDYES then
      RestoreOriginalGame(GameDir)
    else if not FileExists(AddBackslash(GameDir) + 'lua5.1.dll') then
      // The mod's copy went with its files, and the game does not start without one.
      RestoreOriginal(GameDir, 'lua5.1.dll');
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
