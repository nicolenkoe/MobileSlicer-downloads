package ru.mobile.slicer;
class SceneToolsTest{
 public static void main(String[] a)throws Exception{
  float[] m={-5,-10,-15,5,10,15,-5,10,15};
  ModelScene s=new ModelScene(m,null,0,0).copy(0,4,2,5);
  double x=s.bounds(3).mid[0]+s.x,y=s.bounds(3).mid[1]+s.y;
  ModelScene t=SceneTools.transform(s,new int[]{0,1},1,0,0,90);
  if(Math.abs(t.bounds(3).mid[0]+t.x-x)>.001||Math.abs(t.bounds(3).mid[1]+t.y-y)>.001)throw new AssertionError("unselected changed");
  if(t.lengths.length!=4||Math.abs(t.bounds(0).size[0]-20)>.001)throw new AssertionError("group rotation");
  ModelScene d=SceneTools.delete(t,new int[]{0,1});if(d.lengths.length!=2)throw new AssertionError("group delete");
  SceneTools.Arrangement fit=SceneTools.arrange(s,new int[]{0,1,2,3},-40,-40,40,40,5);if(fit.unplaced!=0)throw new AssertionError("arrange");
  for(int i=0;i<fit.scene.lengths.length;i++)for(int j=i+1;j<fit.scene.lengths.length;j++){ModelScene.Bounds p=fit.scene.bounds(i),q=fit.scene.bounds(j);if(Math.abs(p.mid[0]-q.mid[0])<(p.size[0]+q.size[0])/2+5-.001&&Math.abs(p.mid[1]-q.mid[1])<(p.size[1]+q.size[1])/2+5-.001)throw new AssertionError("overlap");}
  // Packed group should sit near the bed centre, not in a corner.
  double loX=1e9,loY=1e9,hiX=-1e9,hiY=-1e9;
  for(int i=0;i<fit.scene.lengths.length;i++){ModelScene.Bounds b=fit.scene.bounds(i);loX=Math.min(loX,b.mid[0]+fit.scene.x-b.size[0]/2);loY=Math.min(loY,b.mid[1]+fit.scene.y-b.size[1]/2);hiX=Math.max(hiX,b.mid[0]+fit.scene.x+b.size[0]/2);hiY=Math.max(hiY,b.mid[1]+fit.scene.y+b.size[1]/2);}
  if(Math.abs((loX+hiX)/2)>8||Math.abs((loY+hiY)/2)>8)throw new AssertionError("not centered");
  if(SceneTools.arrange(s,new int[]{0,1,2,3},-4,-4,4,4,3).unplaced!=4)throw new AssertionError("offbed");
  ModelScene o=SceneTools.orient(s,new int[]{1});if(o.lengths.length!=4||o.mesh.length!=s.mesh.length)throw new AssertionError("orientation");
  System.out.println("Group transform, delete, center-arrange, overflow, auto-orientation PASS");
 }
}
