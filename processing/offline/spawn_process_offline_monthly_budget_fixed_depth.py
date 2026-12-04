# /usr/bin/env python3

import numpy as np
import os
import fileinput
import time as time_sleeper

outputs = np.arange(336,371)
target_depth = 55
sleep_time = 0
dry = False

# Submit a job for each year:
script_dir = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(script_dir, 'tmp_qsub_scripts'), exist_ok=True)
os.chdir(os.path.join(script_dir, 'tmp_qsub_scripts'))
for output in outputs:
    arguments = {'XXOUTPUTXX':str(output),
                 'XXTARGETDEPTHXX':str(target_depth),
                    }

    fscr = 'process_offline_monthly_budget_year_fixed_depth_' + str(output) + '.sub'
    os.system('cp ' + script_dir + '/process_offline_monthly_budget_year_fixed_depth.sub ' + fscr)
    with fileinput.FileInput(fscr, inplace=True) as file:
        for line in file:
            line_out = line
            for arg in arguments.keys():
                line_out = line_out.replace(arg,arguments[arg])
            print(line_out, end='')
    if not dry:
        os.system('qsub ' + fscr)
    if not dry:
        print('Waiting %02ds after output %04d' % (sleep_time,output))
        time_sleeper.sleep(sleep_time)
