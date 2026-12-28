[Code]

// ---------------------------------------------------------------------------
// Putting the original game back, on the way out.
//
// This installer changes nothing in the base game folder: the mod is played on
// OpenHOI3, which only reads the install. The installers up to version 16 set
// the original up for the mod as well, and an install made over one of theirs
// has one uninstall log with it, so what they did is still this uninstaller's
// to undo:
//
//   hoi3_tfh.exe    patched for 4 GB, the original kept as hoi3_tfh.exe.preBlackICE
//   lua5.1.dll      replaced, the original kept as lua5.1.dll.preBlackICE
//   gfx\anims       the 3D unit sprites moved into gfx\anims\backup
//   crash dumps     Windows Error Reporting's LocalDumps for hoi3_tfh.exe
//   DXVK, borderless window   DLLs in the base folder, removed only if asked for
//
// Each is found by what it left behind, so a game none of them touched is asked
// nothing and left alone. A version kept beside this one may still be played on
// the original, which is why none of this is undone when installing.
// ---------------------------------------------------------------------------

const
  BACKUP_SUFFIX = '.preBlackICE';
  EXTRA_FILE_COUNT = 4;

  // What those installers wrote: five dumps, mini (1) or full memory (2).
  WER_DUMP_KEY = 'SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\hoi3_tfh.exe';
  WER_DUMP_COUNT = 5;
  WER_DUMP_TYPE_MINI = 1;
  WER_DUMP_TYPE_FULL = 2;

{ Copy a file's .preBlackICE original back over it. Nothing where there is none. }
procedure RestoreOriginal(const GameDir, Name: String);
var
  Original, Backup: String;
begin
  Original := AddBackslash(GameDir) + Name;
  Backup := Original + BACKUP_SUFFIX;
  if not FileExists(Backup) then
    Exit;
  if CopyFile(Backup, Original, False) then
  begin
    DeleteFile(Backup);
    Log('OriginalGame: restored ' + Name);
  end
  else
    Log('OriginalGame: could not restore ' + Name);
end;

{ Move gfx\anims\backup\* back into gfx\anims. }
procedure RestoreSprites(const GameDir: String);
var
  AnimsDir, BackupDir: String;
  FindRec: TFindRec;
  Names: array of String;
  Count, I: Integer;
begin
  AnimsDir := AddBackslash(GameDir) + 'gfx\anims\';
  BackupDir := AnimsDir + 'backup\';
  if not DirExists(BackupDir) then
    Exit;

  // Collected up front: renaming while the search handle is open is asking for
  // the enumeration to skip entries.
  Count := 0;
  SetArrayLength(Names, 2048);
  if FindFirst(BackupDir + '*', FindRec) then
  begin
    try
      repeat
        if (FindRec.Attributes and FILE_ATTRIBUTE_DIRECTORY) <> 0 then
          Continue;
        if Count >= GetArrayLength(Names) then
          SetArrayLength(Names, Count * 2);
        Names[Count] := FindRec.Name;
        Count := Count + 1;
      until not FindNext(FindRec);
    finally
      FindClose(FindRec);
    end;
  end;

  for I := 0 to Count - 1 do
    RenameFile(BackupDir + Names[I], AnimsDir + Names[I]);

  RemoveDir(BackupDir);
  Log(Format('OriginalGame: moved %d sprite files back', [Count]));
end;

{ The registry view Windows Error Reporting reads: the native one, which this
  32 bit program only reaches through HKLM64. A plain HKLM is redirected into
  Wow6432Node. }
function WerRootKey(): Integer;
begin
  if IsWin64 then
    Result := HKLM64
  else
    Result := HKLM;
end;

{ Whether the key holds exactly what those installers wrote, which is all that
  tells their setting from one the player made. }
function CrashDumpsAreOurs(): Boolean;
var
  Count, DumpType: Cardinal;
begin
  Result := False;
  if not RegQueryDWordValue(WerRootKey(), WER_DUMP_KEY, 'DumpCount', Count) then
    Exit;
  if not RegQueryDWordValue(WerRootKey(), WER_DUMP_KEY, 'DumpType', DumpType) then
    Exit;
  Result := (Count = WER_DUMP_COUNT) and
            ((DumpType = WER_DUMP_TYPE_MINI) or (DumpType = WER_DUMP_TYPE_FULL));
end;

{ Switch the crash dumps off. Dumps already saved stay where they are. }
procedure DisableCrashDumps();
begin
  if not CrashDumpsAreOurs() then
    Exit;
  if RegDeleteKeyIncludingSubkeys(WerRootKey(), WER_DUMP_KEY) then
    Log('OriginalGame: crash dumps disabled for hoi3_tfh.exe');
end;

{ Whether an earlier installer changed anything that can be put back. }
function OriginalGameChanged(const GameDir: String): Boolean;
begin
  Result := FileExists(AddBackslash(GameDir) + 'hoi3_tfh.exe' + BACKUP_SUFFIX) or
            FileExists(AddBackslash(GameDir) + 'lua5.1.dll' + BACKUP_SUFFIX) or
            DirExists(AddBackslash(GameDir) + 'gfx\anims\backup') or
            CrashDumpsAreOurs();
end;

procedure RestoreOriginalGame(const GameDir: String);
begin
  RestoreSprites(GameDir);
  RestoreOriginal(GameDir, 'hoi3_tfh.exe');
  RestoreOriginal(GameDir, 'lua5.1.dll');
  DisableCrashDumps();
end;

{ The files DXVK and the borderless window fix put in the base game folder. }
function ExtraFileName(Index: Integer): String;
begin
  case Index of
    0: Result := 'd3d9.dll';                                    // DXVK
    1: Result := 'dxgi.dll';                                    // DXVK
    2: Result := 'dinput8.dll';                                 // borderless
    3: Result := 'readme_borderless_windowed_with_stretching.md';
  else
    Result := '';
  end;
end;

function DxvkInstalled(const GameDir: String): Boolean;
begin
  Result := FileExists(AddBackslash(GameDir) + 'd3d9.dll') or
            FileExists(AddBackslash(GameDir) + 'dxgi.dll');
end;

function BorderlessInstalled(const GameDir: String): Boolean;
begin
  Result := FileExists(AddBackslash(GameDir) + 'dinput8.dll');
end;

function ExtrasInstalled(const GameDir: String): Boolean;
begin
  Result := DxvkInstalled(GameDir) or BorderlessInstalled(GameDir);
end;

{ Names what is actually there, so the question is about real files rather than
  a list of things the player may never have installed. }
function DescribeExtras(const GameDir: String): String;
begin
  Result := '';
  if DxvkInstalled(GameDir) then
    Result := Result + '   - DXVK (d3d9.dll, dxgi.dll)' + #13#10;
  if BorderlessInstalled(GameDir) then
    Result := Result + '   - the borderless window fix (dinput8.dll)' + #13#10;
end;

{ Delete them. Missing files are simply skipped. v2winfix.ini in the Documents
  folder stays: other Paradox games share it. }
procedure RemoveExtras(const GameDir: String);
var
  I: Integer;
  Target: String;
begin
  for I := 0 to EXTRA_FILE_COUNT - 1 do
  begin
    Target := AddBackslash(GameDir) + ExtraFileName(I);
    if not FileExists(Target) then
      Continue;
    if DeleteFile(Target) then
      Log('OriginalGame: removed ' + ExtraFileName(I))
    else
      Log('OriginalGame: could not remove ' + ExtraFileName(I));
  end;
end;
