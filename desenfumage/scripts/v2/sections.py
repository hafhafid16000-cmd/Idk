import sys,json; sys.path.insert(0,'/home/user/Idk/desenfumage/scripts/v2')
import sim_data as D
P,DO=D.build(); json.dump(dict(P=P,D=DO),open('/tmp/work/sim_new.json','w'),ensure_ascii=False)
