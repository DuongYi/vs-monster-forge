from npc_gestures import *
review.keys=dirs;review.OUT=dest;review.labels=who
if __name__=='__main__':
 for j in sys.argv[1:]:review.render(int(j),True)
