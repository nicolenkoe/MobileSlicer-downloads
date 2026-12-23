package ru.mobile.slicer;
public class ArrangeGroupsTest {
 static float[] box(float x,float y,float z,float w,float h,float d){return new float[]{x,y,z,x+w,y+h,z+d,x+w,y,z+d};}
 public static void main(String[]args)throws Exception{
  float[][] parts={box(0,0,0,20,20,3),box(5,5,3,8,8,.6f),box(20,0,0,10,10,5),box(50,0,0,10,10,5)};
  float[] mesh=new float[36];for(int i=0;i<4;i++)System.arraycopy(parts[i],0,mesh,i*9,9);
  ModelScene s=new ModelScene(mesh,new int[]{9,9,9,9},0,0);ColorPlan p=new ColorPlan(4);for(int i=0;i<4;i++)p.assign(new int[]{i},i%2==0?"000000":"FFFFFF","ABS");
  SceneTools.Arrangement a=ArrangeGroups.arrange(s,new int[]{0,1,2,3},p,-50,-50,50,50,5);
  if(a.unplaced!=0||a.scene.lengths.length!=4)throw new AssertionError("fit");
  for(int axis=0;axis<3;axis++)if(Math.abs((s.bounds(1).mid[axis]-s.bounds(0).mid[axis])-(a.scene.bounds(1).mid[axis]-a.scene.bounds(0).mid[axis]))>.001)throw new AssertionError("assembly changed");
  for(int axis=0;axis<3;axis++)if(Math.abs((s.bounds(2).mid[axis]-s.bounds(0).mid[axis])-(a.scene.bounds(2).mid[axis]-a.scene.bounds(0).mid[axis]))>.001)throw new AssertionError("side touching assembly changed");
  if(ArrangeGroups.arrange(s,new int[]{2,3},p,-3,-3,3,3,5).unplaced!=2)throw new AssertionError("overflow");
  System.out.println("Colored independent objects and rigid touching assembly arrange PASS");
 }
}
