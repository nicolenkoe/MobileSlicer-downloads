package ru.mobile.slicer;
/** Screen-space triangle hit checks; no geometry mutation. */
final class MeshHit {
 static float cross(float ax,float ay,float bx,float by,float x,float y){return (bx-ax)*(y-ay)-(by-ay)*(x-ax);}
 static boolean contains(float[] t,float x,float y){float area=cross(t[0],t[1],t[2],t[3],t[4],t[5]);if(Math.abs(area)<.001f)return false;float a=cross(t[0],t[1],t[2],t[3],x,y),b=cross(t[2],t[3],t[4],t[5],x,y),c=cross(t[4],t[5],t[0],t[1],x,y);return (a>=0&&b>=0&&c>=0)||(a<=0&&b<=0&&c<=0);}
 static float edgeDistanceSquared(float[] t,float x,float y){float area=cross(t[0],t[1],t[2],t[3],t[4],t[5]);if(Math.abs(area)<.001f)return Float.POSITIVE_INFINITY;return Math.min(segment(t[0],t[1],t[2],t[3],x,y),Math.min(segment(t[2],t[3],t[4],t[5],x,y),segment(t[4],t[5],t[0],t[1],x,y)));}
 static float segment(float ax,float ay,float bx,float by,float x,float y){float dx=bx-ax,dy=by-ay,l=dx*dx+dy*dy;if(l<.0001f)return Float.POSITIVE_INFINITY;float p=Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/l));float u=x-ax-p*dx,v=y-ay-p*dy;return u*u+v*v;}
 /** Outer silhouette approximation: a gap is interior only when the same object
  * intersects rays to all four sides of the point. A real triangle always wins. */
 static int interiorObject(java.util.List<float[]> triangles,float x,float y,int count){
  if(count<1||count>100)return -1;int[] masks=new int[count];float[] depth=new float[count];java.util.Arrays.fill(depth,Float.NEGATIVE_INFINITY);
  for(float[] t:triangles){int obj=(int)t[8];if(obj<0||obj>=count||Math.abs(cross(t[0],t[1],t[2],t[3],t[4],t[5]))<.001f)continue;
   int bits=0;for(int a=0;a<3;a++){int b=(a+1)%3;float ax=t[2*a],ay=t[2*a+1],bx=t[2*b],by=t[2*b+1];
    if((ay<=y&&by>=y||by<=y&&ay>=y)&&Math.abs(by-ay)>.0001f){float px=ax+(bx-ax)*(y-ay)/(by-ay);if(px<x)bits|=1;else if(px>x)bits|=2;}
    if((ax<=x&&bx>=x||bx<=x&&ax>=x)&&Math.abs(bx-ax)>.0001f){float py=ay+(by-ay)*(x-ax)/(bx-ax);if(py<y)bits|=4;else if(py>y)bits|=8;}
   }
   if(bits!=0){masks[obj]|=bits;depth[obj]=Math.max(depth[obj],t[6]);}
  }
  int chosen=-1;float closest=Float.NEGATIVE_INFINITY;for(int i=0;i<count;i++)if(masks[i]==15&&depth[i]>closest){chosen=i;closest=depth[i];}return chosen;
 }
}
