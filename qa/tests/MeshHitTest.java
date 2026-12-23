package ru.mobile.slicer;
public class MeshHitTest {
 public static void main(String[] args){
  if(MeshHit.contains(new float[]{1,1,1,1,1,1},200,200))throw new AssertionError("degenerate captures entire screen");
  float[] t={0,0,10,0,0,10};
  if(!MeshHit.contains(t,2,2)||MeshHit.contains(t,9,9)||MeshHit.edgeDistanceSquared(t,2,-1)!=1)throw new AssertionError("triangle");
  if(!MeshHit.contains(new float[]{0,10,10,0,0,0},2,2))throw new AssertionError("reverse winding");
  java.util.List<float[]> ring=new java.util.ArrayList<>();rect(ring,0,0,10,2,0);rect(ring,0,8,10,10,0);rect(ring,0,2,2,8,0);rect(ring,8,2,10,8,0);
  if(MeshHit.interiorObject(ring,5,5,1)!=0||MeshHit.interiorObject(ring,11,5,1)!=-1)throw new AssertionError("hole/perimeter");
  java.util.List<float[]> u=new java.util.ArrayList<>();rect(u,0,0,2,10,0);rect(u,8,0,10,10,0);rect(u,2,8,8,10,0);if(MeshHit.interiorObject(u,5,5,1)!=-1)throw new AssertionError("open concavity");
  java.util.List<float[]> spaced=new java.util.ArrayList<>();rect(spaced,0,0,2,10,0);rect(spaced,8,0,10,10,1);if(MeshHit.interiorObject(spaced,5,5,2)!=-1)throw new AssertionError("gap between objects");
  System.out.println("Precise triangle selection, degenerate exclusion, edge tolerance PASS");
 }
 static void rect(java.util.List<float[]> a,float x,float y,float r,float b,int id){a.add(new float[]{x,y,r,y,r,b,0,1,id});a.add(new float[]{x,y,r,b,x,b,0,1,id});}
}
