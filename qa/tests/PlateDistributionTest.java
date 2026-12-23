package ru.mobile.slicer;
import java.util.*;
public class PlateDistributionTest {
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception {
 float[] a={0,0,0,200,0,0,0,200,10,0,0,0,0,200,10,0,0,20};
 float[] m=new float[a.length*3];for(int i=0;i<3;i++)System.arraycopy(a,0,m,i*a.length,a.length);
 ModelScene src=new ModelScene(m.clone(),new int[]{a.length,a.length,a.length},0,0);
 List<ModelScene> plates=SceneTools.distribute(src,-128,-128,128,128,5);
 check(plates.size()==3,"three large models three plates");
 for(ModelScene s:plates){check(s.lengths.length==1,"one per plate");ModelScene.Bounds b=s.bounds(0);check(b.mid[0]+s.x-b.size[0]/2>=-123.01&&b.mid[0]+s.x+b.size[0]/2<=123.01,"within X");check(b.mid[1]+s.y-b.size[1]/2>=-123.01&&b.mid[1]+s.y+b.size[1]/2<=123.01,"within Y");}
 float[] small=a.clone();for(int i=0;i<small.length;i++)small[i]/=4;for(int i=0;i<3;i++)System.arraycopy(small,0,m,i*small.length,small.length);List<ModelScene> compact=SceneTools.distribute(new ModelScene(m,new int[]{small.length,small.length,small.length},0,0),-128,-128,128,128,5);check(compact.size()==1&&compact.get(0).lengths.length==3,"small models one plate");
 boolean failed=false;try{SceneTools.distribute(src,0,0,100,100,5);}catch(java.io.IOException e){failed=true;}check(failed,"oversize rejected");
 System.out.println("Virtual plate distribution, bounds, oversize PASS");
 }
}
