"""Optional Windows monthly reminder. Does not collect or publish data."""
import ctypes, datetime as dt, os, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
NAME="FoodTubeMonthlyReview"
def main():
    if os.name!="nt": print("Windows 전용 알림입니다."); return 1
    if "--register" in sys.argv:
        # schtasks accepts one quoted executable + script argument.
        cmd=subprocess.list2cmdline([sys.executable,str(Path(__file__).resolve())])
        result=subprocess.run(["schtasks","/Create","/TN",NAME,"/SC","MONTHLY","/D","1","/ST","09:00","/TR",cmd,"/IT","/F"])
        return result.returncode
    if "--remove" in sys.argv:
        return subprocess.run(["schtasks","/Delete","/TN",NAME,"/F"]).returncode
    import json
    from monthly_update import KST
    status=json.loads((ROOT/"assets/update_status.json").read_text(encoding="utf-8"))
    month=dt.datetime.now(KST).strftime("%Y-%m")
    if str(status.get("last_monthly_check") or "").startswith(month): return 0
    if ctypes.windll.user32.MessageBoxW(None,"FoodTube 월간 점검입니다. 관리자에서 최신 CSV와 영상 자료를 검토하시겠습니까?","FoodTube",0x24)==6:
        subprocess.Popen([sys.executable,str(ROOT/"tools/admin.py")],cwd=str(ROOT))
    return 0
if __name__=="__main__":sys.exit(main())
