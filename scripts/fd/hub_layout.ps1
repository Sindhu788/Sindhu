# FD Phase 2.6: shortcuts (.lnk files, NOT junctions), README files and loose-file moves inside D:\SINDHU_HUB. No deletes.
# A .lnk is a plain file: deleting it in Explorer can never reach the real folder (unlike a junction).
$ErrorActionPreference = 'Stop'
$Hub = 'D:\SINDHU_HUB'
$sh = New-Object -ComObject WScript.Shell
function New-Link($dir, $name, $target) {
    if (-not (Test-Path -LiteralPath $target)) { "target missing, no link: $target"; return }
    $p = Join-Path $dir ($name + '.lnk')
    if (Test-Path -LiteralPath $p) { "kept $p"; return }
    $l = $sh.CreateShortcut($p); $l.TargetPath = $target; $l.Save(); "link $p -> $target"
}
function Put-Text($path, $text) { if (-not (Test-Path -LiteralPath $path)) { Set-Content -LiteralPath $path -Value $text -Encoding UTF8; "wrote $path" } else { "kept $path" } }

New-Link "$Hub\01_Main_Code" 'SINDHU main repo (D-sindhu)' 'D:\sindhu'
foreach ($w in @(@('h1_deploy (push yahin se)', 'D:\sindhu_h1'), @('m2_work (kaam yahan)', 'D:\sindhu_m2'), @('m1_mobile', 'D:\sindhu_m1'), @('g1', 'D:\sindhu_g1'), @('merge', 'D:\sindhu_merge'))) { New-Link "$Hub\02_Worktrees" $w[0] $w[1] }
New-Link "$Hub\03_App_Releases" 'sindhu_releases (APK, AAB, hashes)' 'D:\sindhu_releases'
New-Link "$Hub\06_Research_Runs" 'sindhu_runtime (chalta runtime)' 'D:\sindhu_runtime'
New-Link "$Hub\07_Backups" 'sindhu_backup_phase0 (11 GB, apni jagah)' 'D:\sindhu_backup_phase0'
foreach ($v in 'sindhu_venv', 'sindhu_venv_bt', 'sindhu_venv_data', 'sindhu_venv_stable') { New-Link "$Hub\10_Python_Environments" $v ("D:\" + $v) }
New-Link "$Hub\09_Reports_and_Docs" 'docs (repo ke andar, m2)' 'D:\sindhu_m2\docs'

Put-Text "$Hub\01_Main_Code\README.txt" "Yahan asli repo ka SHORTCUT hai. Asli folder D:\sindhu hai (36 GB, git). Windows mein D:\sindhu aur D:\SINDHU ek hi folder hain, isliye hub ka naam SINDHU_HUB rakha."
Put-Text "$Hub\02_Worktrees\README.txt" "Git worktrees (alag branch ki alag copy). Is folder ke andar jo folders hain wo ASLI hain (git worktree move se aaye). Purane raste (D:\sindhu_p3 jaise) chhupe shortcuts (junction) hain taaki purane scripts chalte rahein. Shortcuts (.lnk) wale: h1 (deploy), m2 (kaam), m1/g1/merge (abhi unmein badlav pade hain, isliye apni jagah)."
Put-Text "$Hub\03_App_Releases\README.txt" "APK/AAB aur checksums D:\sindhu_releases mein hain (apni jagah, sirf shortcut). Latest: 1.2.0. SHA-256 file wahin SHA256SUMS.txt mein."
Put-Text "$Hub\04_Keys_PRIVATE\README.txt" "KEYSTORE YAHAN NAHI HAI. Asli folder: D:\sindhu_keys (jaan-boojh kar koi shortcut/junction nahi, taaki galti se delete na ho). Is folder ko USB par COPY karke rakho. Kisi ko bhejna/zip karna/upload karna mana hai."
Put-Text "$Hub\05_Market_Data\README.txt" "Market data (candles, research data). Ye ASLI folders hain. Purane raste chhupe shortcuts (junction) hain. Research ka sealed data yahan nahi hai."
Put-Text "$Hub\06_Research_Runs\README.txt" "Research runs ke output (g1_run, school_run, suites...). ASLI folders. Chalta runtime (sindhu_runtime) apni jagah, yahan shortcut."
Put-Text "$Hub\07_Backups\README.txt" "Chhote backups yahan asli rakhe hain. Bada (11 GB) sindhu_backup_phase0 jaan-boojh kar apni jagah hai (hub galti se delete ho gaya to Recycle Bin mein bhi nahi samayega)."
Put-Text "$Hub\08_Book\README.txt" "SINDHU Book PDF yahan. Cover: final PNG ka naam SINDHU_BOOK_COVER_FINAL.png rakho aur cover\ folder mein daalo, phir kitab dobara banegi."
Put-Text "$Hub\09_Reports_and_Docs\README.txt" "run_logs = test/research run ke logs (pehle 9_Archive mein the). docs = repo ke docs ka shortcut. old_notes = purani chhoti text files jo D: ke root par thi."
Put-Text "$Hub\10_Python_Environments\README.txt" "Python venvs ke SHORTCUTS. Asli venvs D:\ par apni jagah hain kyunki scripts unke rasta pakadte hain (move karne se tootte)."
Put-Text "$Hub\11_Caches_and_Temp\README.txt" "Caches (g1_cache, p4_cache). ASLI folders; purane raste chhupe shortcuts."
Put-Text "$Hub\12_Old_Tests_and_Experiments\README.txt" "Purane test-run folders (sindhu_m_run, sindhu_school_run_smoke). Recycle Bin se wapas copy kiye gaye the."
Put-Text "$Hub\_outbox\README.txt" "Telegram ke pending message/files. Credentials (NX-1) milne par: python scripts/tg_send.py --flush"
Put-Text "$Hub\DELETE_MAT_KARO.txt" "IS HUB FOLDER KO EXPLORER MEIN DELETE MAT KARO.`r`nIsme asli folders hain (worktrees, data, backups). Delete hone par bade folder Recycle Bin mein samayenge bhi nahi aur hamesha ke liye ja sakte hain.`r`nKuch hatana ho to pehle docs\FOLDER_MAP.md padho. (Ye hub 21 aur 22 Nov ko delete ho chuka hai: docs\DELETED_FOLDERS_REPORT.md)"
Put-Text "$Hub\README.txt" "SINDHU_HUB = SINDHU ke saare folders ek jagah. Naksha: D:\sindhu_m2\docs\FOLDER_MAP.md. Shortcut (.lnk) = sirf rasta; ASLI folder (bina shortcut icon) = yahin rakha hua; chhupe junctions D: ke root par purane naamon se hain (docs\FOLDER_COMPAT.md). Keystore D:\sindhu_keys alag hai, yahan nahi."

# loose text files at the D: root -> 09_Reports_and_Docs\old_notes (Move-Item, same drive)
New-Item -ItemType Directory -Force -Path "$Hub\09_Reports_and_Docs\old_notes" | Out-Null
foreach ($f in 'sindhu_m1_after.txt', 'sindhu_m1_baseline.txt', 'sindhu_m1_build.txt', 'sindhu_m1_build_dbg.txt', 'sindhu_m2_push.txt') {
    $s = "D:\$f"; $d = "$Hub\09_Reports_and_Docs\old_notes\$f"
    if ((Test-Path -LiteralPath $s) -and -not (Test-Path -LiteralPath $d)) { Move-Item -LiteralPath $s -Destination $d; "moved $s -> $d" }
}
$srcPdf = 'D:\sindhu_m2\docs\book\SINDHU_Book_v1.pdf'; $dstPdf = "$Hub\08_Book\SINDHU_Book_v1.pdf"
if (-not (Test-Path -LiteralPath $dstPdf)) { Copy-Item -LiteralPath $srcPdf -Destination $dstPdf; "book copied" }
elseif ((Get-FileHash $srcPdf).Hash -eq (Get-FileHash $dstPdf).Hash) { "book copy in hub is identical (kept)" }
else { Copy-Item -LiteralPath $srcPdf -Destination "$Hub\08_Book\SINDHU_Book_v1_$(Get-Date -Format yyyyMMdd_HHmm).pdf"; "book differs: new copy saved under a dated name (old kept)" }
