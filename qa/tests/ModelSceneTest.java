package ru.mobile.slicer;
import java.util.*;
class ModelSceneTest{
 public static void main(String[] args)throws Exception{
  float[] m={-5,-10,-15,5,10,15,-5,10,15};
  ModelScene a=new ModelScene(m,null,0,0).copy(0,10,5,2);
  if(a.lengths.length!=10||ModelScene.inferCopies(a.mesh,m).length!=10)throw new AssertionError("copies");
  double x=a.bounds(0).mid[0]+a.x,y=a.bounds(0).mid[1]+a.y;
  ModelScene b=a.transform(3,1,0,0,90);
  if(Math.abs(b.bounds(0).mid[0]+b.x-x)>.001||Math.abs(b.bounds(0).mid[1]+b.y-y)>.001)throw new AssertionError("untouched object moved");
  if(Math.abs(b.bounds(3).size[0]-20)>.001)throw new AssertionError("rotation");
  ModelScene c=b.transform(3,2,190,0,0);
  if(Math.abs(c.bounds(3).mid[0]+c.x-190)>.001)throw new AssertionError("absolute placement");
  ModelScene e=new ModelScene(m,null,0,0).copy(0,3,3,5).copy(0,2,2,5);for(int i=0;i<e.lengths.length;i++)for(int j=i+1;j<e.lengths.length;j++){ModelScene.Bounds x1=e.bounds(i),x2=e.bounds(j);if(Math.abs(x1.mid[0]-x2.mid[0])<(x1.size[0]+x2.size[0])/2-.001&&Math.abs(x1.mid[1]-x2.mid[1])<(x1.size[1]+x2.size[1])/2-.001)throw new AssertionError("copy overlap");}
  ModelScene d=c.delete(3);if(d.lengths.length!=9)throw new AssertionError("delete");
  if(Math.abs(d.bounds(0).mid[0]+d.x-x)>.001)throw new AssertionError("delete changed others");
  if(ModelScene.inferCopies(new float[18],m)!=null)throw new AssertionError("false inference");
  System.out.println("Independent scene copies, rotation, placement, deletion and legacy recovery passed");
 }
}
