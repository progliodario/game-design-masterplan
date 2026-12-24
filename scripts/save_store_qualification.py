#!/usr/bin/env python3
"""Run SaveStore process-crash regressions on a disposable target filesystem; not a power-loss test."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json, os, platform, re, shutil, subprocess, sys, tempfile
from pathlib import Path
REFERENCE_ROOT=Path(__file__).resolve().parents[1]/"prototype"/"reference_sim"
TEST_PATTERN="test_save_store.py"
REQUIRED_PROCESS_CRASH_TESTS=(
    "test_abrupt_process_exit_after_replace_keeps_new_save_and_previous_backup",
    "test_abrupt_exit_during_autosave_rotation_restores_previous_generations",
)

def validate_workspace(raw: str) -> Path:
    path=Path(raw).expanduser()
    if not path.exists() or not path.is_dir():
        raise ValueError("workspace must be an existing directory on the target filesystem")
    if path.is_symlink():
        raise ValueError("workspace must not be a symbolic link")
    return path.resolve(strict=True)

def build_report(*, filesystem_label, device_label, scratch_retained, return_code,
                 timed_out, output, started_at, finished_at):
    match=re.search(r"Ran (\d+) tests? in ",output)
    observed=[name for name in REQUIRED_PROCESS_CRASH_TESTS if name in output]
    missing=[name for name in REQUIRED_PROCESS_CRASH_TESTS if name not in output]
    coverage_complete=not missing
    return {
      "schema_version":1,"started_at_utc":started_at,"finished_at_utc":finished_at,
      "environment":{"os":platform.system(),"os_release":platform.release(),
        "architecture":platform.machine(),"python":platform.python_version(),
        "filesystem_label":filesystem_label,"device_label":device_label or None},
      "workload":{"suite":"SaveStore unittest module","test_pattern":TEST_PATTERN,
        "test_count_reported_by_unittest":int(match.group(1)) if match else None,
        "required_process_crash_tests":list(REQUIRED_PROCESS_CRASH_TESTS),
        "observed_process_crash_tests":observed,
        "missing_process_crash_tests":missing,
        "process_crash_coverage_complete":coverage_complete,
        "temporary_files_redirected_to_workspace":True},
      "result":{"status":"timed_out" if timed_out else ("passed" if return_code==0 and coverage_complete else "failed"),
        "return_code":return_code,"timed_out":timed_out,"scratch_retained":scratch_retained,
        "required_coverage_complete":coverage_complete},
      "evidence_limits":{"physical_power_loss_tested":False,"storage_controller_cache_tested":False,
        "network_filesystem_semantics_qualified":False,"android_device_qualification_established":False,
        "statement":"A pass demonstrates only that this process-level regression workload passed on the recorded environment; it does not establish power-loss durability, controller-cache behaviour, network-filesystem semantics or Android device qualification."}}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace",required=True,help="existing disposable directory on the filesystem under test")
    parser.add_argument("--filesystem-label",required=True,help="operator-supplied label, e.g. NTFS, ext4 or APFS")
    parser.add_argument("--device-label",default="",help="optional non-identifying device class")
    parser.add_argument("--report",type=Path,help="optional JSON report destination")
    parser.add_argument("--timeout-seconds",type=int,default=300)
    parser.add_argument("--keep-scratch",action="store_true")
    args=parser.parse_args(argv)
    if not args.filesystem_label.strip() or len(args.filesystem_label)>80: parser.error("--filesystem-label must contain 1 to 80 characters")
    if len(args.device_label)>80: parser.error("--device-label must contain at most 80 characters")
    if not 1<=args.timeout_seconds<=3600: parser.error("--timeout-seconds must be between 1 and 3600")
    try: workspace=validate_workspace(args.workspace)
    except (OSError,ValueError) as exc: parser.error(str(exc))
    scratch=Path(tempfile.mkdtemp(prefix="lsw-savestore-qualification-",dir=workspace))
    started=datetime.now(timezone.utc).isoformat()
    env=os.environ.copy()
    for key in ("TMPDIR","TEMP","TMP"): env[key]=str(scratch)
    src=str(REFERENCE_ROOT/"src")
    env["PYTHONPATH"]=src+(os.pathsep+env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    command=[sys.executable,"-m","unittest","discover","-s","tests","-p",TEST_PATTERN,"-v"]
    return_code=None; timed_out=False; output=""
    try:
        print("SaveStore filesystem qualification: process-level tests only.",flush=True)
        print(f"Filesystem label: {args.filesystem_label}",flush=True)
        try:
            done=subprocess.run(command,cwd=REFERENCE_ROOT,env=env,text=True,
                stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=args.timeout_seconds,check=False)
            return_code,output=done.returncode,done.stdout
        except subprocess.TimeoutExpired as exc:
            timed_out=True
            partial=exc.stdout or ""
            output=partial.decode(errors="replace") if isinstance(partial,bytes) else partial
            output+=f"\nHarness timeout after {args.timeout_seconds} seconds.\n"
    finally:
        if not args.keep_scratch: shutil.rmtree(scratch,ignore_errors=False)
    print(output,end="" if output.endswith("\n") else "\n",flush=True)
    if args.keep_scratch: print(f"Scratch retained at: {scratch}",flush=True)
    report=build_report(filesystem_label=args.filesystem_label.strip(),device_label=args.device_label.strip(),
        scratch_retained=args.keep_scratch,return_code=return_code,timed_out=timed_out,output=output,
        started_at=started,finished_at=datetime.now(timezone.utc).isoformat())
    rendered=json.dumps(report,indent=2,sort_keys=True)+"\n"
    if args.report:
        args.report.parent.mkdir(parents=True,exist_ok=True)
        temp=args.report.with_name(args.report.name+".tmp")
        temp.write_text(rendered,encoding="utf-8"); os.replace(temp,args.report)
        print(f"JSON report written to {args.report}",flush=True)
    else: print(rendered,flush=True)
    return 124 if timed_out else (return_code if return_code is not None else 1)
if __name__=="__main__": raise SystemExit(main())
