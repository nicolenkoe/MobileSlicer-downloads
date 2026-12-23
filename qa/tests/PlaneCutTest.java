package ru.mobile.slicer;
public class PlaneCutTest {
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 static double volume(float[] a){double sum=0;for(int i=0;i<a.length;i+=9){double x=a[i],y=a[i+1],z=a[i+2],u=a[i+3],v=a[i+4],w=a[i+5],r=a[i+6],q=a[i+7],p=a[i+8];sum+=x*(v*p-w*q)+y*(w*r-u*p)+z*(u*q-v*r);}return Math.abs(sum/6);}
 static float[] prism(){float[][] q={{0,0},{10,0},{10,4},{4,4},{4,10},{0,10}};int[][] tri={{0,1,3},{1,2,3},{0,3,5},{3,4,5}};float[] mesh=new float[(tri.length*2+q.length*2)*9];int at=0;for(int[] t:tri){for(int i:new int[]{t[2],t[1],t[0]}){mesh[at++]=q[i][0];mesh[at++]=q[i][1];mesh[at++]=0;}for(int i:t){mesh[at++]=q[i][0];mesh[at++]=q[i][1];mesh[at++]=10;}}for(int i=0;i<q.length;i++){int j=(i+1)%q.length;for(int[] v:new int[][]{{i,0},{j,0},{j,10},{i,0},{j,10},{i,10}}){mesh[at++]=q[v[0]][0];mesh[at++]=q[v[0]][1];mesh[at++]=v[1];}}return mesh;}
 public static void main(String[] args)throws Exception{
 float[][] v={{0,0,0},{10,0,0},{10,10,0},{0,10,0},{0,0,10},{10,0,10},{10,10,10},{0,10,10}};
 int[][] faces={{0,2,1},{0,3,2},{4,5,6},{4,6,7},{0,1,5},{0,5,4},{1,2,6},{1,6,5},{2,3,7},{2,7,6},{3,0,4},{3,4,7}};
 float[] m=new float[faces.length*9];int k=0;for(int[] f:faces)for(int i:f)for(float x:v[i])m[k++]=x;
 for(int axis=0;axis<3;axis++){float[][] halves=PlaneCut.cut(m,axis,4);PlaneCut.closed(halves[0]);PlaneCut.closed(halves[1]);check(Math.abs(ModelGeometry.dimensions(halves[0])[axis]-4)<.001,"low");check(Math.abs(ModelGeometry.dimensions(halves[1])[axis]-6)<.001,"high");check(Math.abs(volume(m)-volume(halves[0])-volume(halves[1]))<.001,"conserves box volume");}
 ModelScene result=PlaneCut.sceneCut(new ModelScene(m,null,0,0),0,2,40);check(result.lengths.length==2,"two independent parts");check(result.bounds(1).mid[0]>result.bounds(0).mid[0],"separated");
 boolean reject=false;try{PlaneCut.cut(new float[]{0,0,0,10,0,0,0,10,0},0,4);}catch(java.io.IOException e){reject=true;}check(reject,"open mesh rejected");
 float[] concave=prism();float[][] parts=PlaneCut.cut(concave,2,4);check(Math.abs(volume(concave)-volume(parts[0])-volume(parts[1]))<.001,"concave volume");float[] pair=new float[m.length*2];System.arraycopy(m,0,pair,0,m.length);System.arraycopy(m,0,pair,m.length,m.length);for(int j=m.length;j<pair.length;j+=3)pair[j]+=20;reject=false;try{PlaneCut.cut(pair,2,4);}catch(java.io.IOException e){reject=true;}check(reject,"multiple cut contours rejected");System.out.println("Closed box and concave prism cuts, caps, conserved volume, multiple/open contour rejection PASS");
 }
}
