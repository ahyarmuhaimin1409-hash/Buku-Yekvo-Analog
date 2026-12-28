from pathlib import Path
import subprocess
for f in sorted(Path('.').glob('*.cir')):
 if Path('validasi.csv').exists() and not f.name.startswith(('stage_tt','ch6_')):continue
 log=f.with_suffix('.log')
 with log.open('w') as out:subprocess.run(['ngspice','-n','-b',str(f)],stdout=out,stderr=subprocess.STDOUT)
 s=log.read_text().lower()
 if 'error' in s or 'aborted' in s or 'no. of data rows' not in s:raise RuntimeError(log)
 print(f,'OK')
