"""Rad fuer cars2.py"""
import math
def wheel(b,x,y,r,w,sd,hub='alu'):
    from mathutils import Matrix
    O=b.M; b.M=O@Matrix.Translation((x,y,r))@Matrix.Rotation(-sd*math.pi/2,4,'X'); h=w/2
    b.lathe([(r*.62,-h),(r*.93,-h),(r,-h*.65),(r,h*.65),(r*.93,h),(r*.66,h),(r*.64,h*.75)],'tyre',36); b.lathe([(r*.65,h*.8),(r*.6,h*.88),(r*.57,h*.45),(r*.2,h*.62),(r*.17,h*.85),(0,h*.88)],hub,36)
    for i in range(10): a=i/10*math.tau; b.cbox(r*.4*math.cos(a),r*.4*math.sin(a),h*.56,r*.13,r*.07,.012,'black',rz=a)
    b.M=O
