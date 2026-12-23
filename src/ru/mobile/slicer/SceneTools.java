package ru.mobile.slicer;
import java.io.*;
import java.util.*;
/** Operations on independently preserved object ranges. All coordinates are in millimeters. */
final class SceneTools{
 static int[] checked(ModelScene s,int[] ids)throws IOException{TreeSet<Integer> set=new TreeSet<>();for(int i:ids){if(i<0||i>=s.lengths.length)throw new IOException("Объект не найден");set.add(i);}if(set.isEmpty())throw new IOException("Выберите объекты");int[] out=new int[set.size()];int p=0;for(int i:set)out[p++]=i;return out;}
 static float[] group(ModelScene s,int[] ids)throws IOException{ids=checked(s,ids);long n=0;for(int i:ids)n+=s.lengths[i];float[] a=new float[(int)n];int p=0;for(int i:ids){System.arraycopy(s.mesh,s.start(i),a,p,s.lengths[i]);p+=s.lengths[i];}return a;}
 static ModelScene.Bounds bounds(ModelScene s,int[] ids)throws IOException{ids=checked(s,ids);ModelScene.Bounds result=s.bounds(ids[0]);double[] lo=new double[3],hi=new double[3];for(int j=0;j<3;j++){lo[j]=result.mid[j]-result.size[j]/2;hi[j]=result.mid[j]+result.size[j]/2;}for(int i=1;i<ids.length;i++){ModelScene.Bounds b=s.bounds(ids[i]);for(int j=0;j<3;j++){lo[j]=Math.min(lo[j],b.mid[j]-b.size[j]/2);hi[j]=Math.max(hi[j],b.mid[j]+b.size[j]/2);}}for(int j=0;j<3;j++){result.mid[j]=(lo[j]+hi[j])/2;result.size[j]=(float)(hi[j]-lo[j]);}return result;}
 static ModelScene transform(ModelScene s,int[] ids,int mode,double a,double b,double c)throws IOException{ids=checked(s,ids);if(ids.length==1)return s.transform(ids[0],mode,a,b,c);float[] selected=group(s,ids);ModelScene.Bounds old=new ModelScene.Bounds(selected,0,selected.length);for(int j=0;j<selected.length;j++)selected[j]-=(float)old.mid[j%3];if(mode==0)selected=ModelGeometry.scale(selected,a,b,c);else if(mode==1)selected=ModelGeometry.rotate(ModelGeometry.rotate(ModelGeometry.rotate(selected,0,a),1,b),2,c);ModelScene.Bounds changed=new ModelScene.Bounds(selected,0,selected.length);double[] center=old.mid.clone();if(mode==2){center[0]=a-s.x;center[1]=b-s.y;}center[2]=old.mid[2]-old.size[2]/2+changed.size[2]/2-changed.mid[2];for(int j=0;j<selected.length;j++)selected[j]+=(float)center[j%3];float[] result=s.mesh.clone();int at=0;for(int i:ids){System.arraycopy(selected,at,result,s.start(i),s.lengths[i]);at+=s.lengths[i];}return ModelScene.recenter(result,s.lengths,s.x,s.y);}
 static ModelScene delete(ModelScene s,int[] ids)throws IOException{ids=checked(s,ids);if(ids.length==s.lengths.length)throw new IOException("Последние объекты");HashSet<Integer> removed=new HashSet<>();int length=s.mesh.length;for(int i:ids){removed.add(i);length-=s.lengths[i];}float[] result=new float[length];int[] ranges=new int[s.lengths.length-ids.length];int at=0,k=0;for(int i=0;i<s.lengths.length;i++)if(!removed.contains(i)){System.arraycopy(s.mesh,s.start(i),result,at,s.lengths[i]);ranges[k++]=s.lengths[i];at+=s.lengths[i];}return ModelScene.recenter(result,ranges,s.x,s.y);}
 static final class Rect{final double x,y,w,h;Rect(double x,double y,double w,double h){this.x=x;this.y=y;this.w=w;this.h=h;}boolean collides(Rect r,double gap){return x<r.x+r.w+gap-.0001&&x+w+gap>r.x+.0001&&y<r.y+r.h+gap-.0001&&y+h+gap>r.y+.0001;}}
 static final class Arrangement{final ModelScene scene;final int unplaced;Arrangement(ModelScene s,int n){scene=s;unplaced=n;}}
 /** Pack selected objects from the bed centre outward, like Bambu Studio arrange. Gap is the clear spacing between neighbouring boxes. */
 static Arrangement arrange(ModelScene s,int[] ids,double minX,double minY,double maxX,double maxY,double gap)throws IOException{
  ids=checked(s,ids);if(!Double.isFinite(gap)||gap<.5||gap>50||maxX<=minX||maxY<=minY)throw new IOException("Некорректная область стола");
  double bedCx=(minX+maxX)/2,bedCy=(minY+maxY)/2,margin=Math.max(1,Math.min(gap,5));
  HashSet<Integer> chosen=new HashSet<>();for(int id:ids)chosen.add(id);
  ArrayList<Rect> obstacles=new ArrayList<>();for(int i=0;i<s.lengths.length;i++)if(!chosen.contains(i)){ModelScene.Bounds b=s.bounds(i);obstacles.add(new Rect(b.mid[0]+s.x-b.size[0]/2,b.mid[1]+s.y-b.size[1]/2,b.size[0],b.size[1]));}
  Integer[] order=Arrays.stream(ids).boxed().toArray(Integer[]::new);Map<Integer,Double> areas=new HashMap<>();for(int id:ids){ModelScene.Bounds b=s.bounds(id);areas.put(id,(double)b.size[0]*b.size[1]);}Arrays.sort(order,(a,b)->Double.compare(areas.get(b),areas.get(a)));
  float[] m=s.mesh.clone();int unplaced=0;ArrayList<Rect> placed=new ArrayList<>();Map<Integer,Rect> seats=new HashMap<>();
  double outsideX=maxX+gap;for(Rect r:obstacles)outsideX=Math.max(outsideX,r.x+r.w+gap);
  for(int id:order){
   ModelScene.Bounds b=s.bounds(id);double w=b.size[0],h=b.size[1];
   ArrayList<Rect> candidates=new ArrayList<>();
   candidates.add(new Rect(bedCx-w/2,bedCy-h/2,w,h));
   for(Rect r:placed){
    candidates.add(new Rect(r.x+r.w+gap,r.y,w,h));
    candidates.add(new Rect(r.x-w-gap,r.y,w,h));
    candidates.add(new Rect(r.x,r.y+r.h+gap,w,h));
    candidates.add(new Rect(r.x,r.y-h-gap,w,h));
    candidates.add(new Rect(r.x+r.w+gap,r.y+(r.h-h)/2,w,h));
    candidates.add(new Rect(r.x-w-gap,r.y+(r.h-h)/2,w,h));
    candidates.add(new Rect(r.x+(r.w-w)/2,r.y+r.h+gap,w,h));
    candidates.add(new Rect(r.x+(r.w-w)/2,r.y-h-gap,w,h));
   }
   // Spiral-ish grid from the bed centre for denser fills.
   double step=Math.max(2,Math.min(w,h)/2);
   for(int ring=0;ring<=24;ring++)for(int kx=-ring;kx<=ring;kx++)for(int ky=-ring;ky<=ring;ky++){
    if(Math.max(Math.abs(kx),Math.abs(ky))!=ring)continue;
    candidates.add(new Rect(bedCx-w/2+kx*step,bedCy-h/2+ky*step,w,h));
   }
   Rect best=null;double bestScore=Double.POSITIVE_INFINITY;
   for(Rect candidate:candidates){
    if(candidate.x<minX+margin-.001||candidate.y<minY+margin-.001||candidate.x+w>maxX-margin+.001||candidate.y+h>maxY-margin+.001)continue;
    boolean fit=true;for(Rect r:obstacles)if(candidate.collides(r,gap)){fit=false;break;}if(!fit)continue;
    for(Rect r:placed)if(candidate.collides(r,gap)){fit=false;break;}if(!fit)continue;
    double dx=candidate.x+w/2-bedCx,dy=candidate.y+h/2-bedCy;double score=dx*dx+dy*dy;
    if(score<bestScore-1e-9){bestScore=score;best=candidate;}
   }
   if(best==null){best=new Rect(outsideX,bedCy-h/2,w,h);outsideX+=w+gap;unplaced++;}
   placed.add(best);seats.put(id,best);
  }
  // Recentre the packed selection on the bed when everything fitted, matching Bambu's centred plate look.
  if(unplaced==0&&!placed.isEmpty()){
   double loX=Double.POSITIVE_INFINITY,loY=Double.POSITIVE_INFINITY,hiX=Double.NEGATIVE_INFINITY,hiY=Double.NEGATIVE_INFINITY;
   for(Rect r:placed){loX=Math.min(loX,r.x);loY=Math.min(loY,r.y);hiX=Math.max(hiX,r.x+r.w);hiY=Math.max(hiY,r.y+r.h);}
   double shiftX=bedCx-(loX+hiX)/2,shiftY=bedCy-(loY+hiY)/2;
   if(loX+shiftX>=minX+margin-.001&&loY+shiftY>=minY+margin-.001&&hiX+shiftX<=maxX-margin+.001&&hiY+shiftY<=maxY-margin+.001){
    boolean clear=true;for(Rect r:placed){Rect moved=new Rect(r.x+shiftX,r.y+shiftY,r.w,r.h);for(Rect o:obstacles)if(moved.collides(o,gap)){clear=false;break;}if(!clear)break;}
    if(clear){ArrayList<Rect> recentered=new ArrayList<>();for(Rect r:placed)recentered.add(new Rect(r.x+shiftX,r.y+shiftY,r.w,r.h));placed=recentered;int k=0;for(int id:order)seats.put(id,placed.get(k++));}
   }
  }
  for(int id:order){Rect best=seats.get(id);ModelScene.Bounds b=s.bounds(id);double dx=best.x+best.w/2-(b.mid[0]+s.x),dy=best.y+best.h/2-(b.mid[1]+s.y);int start=s.start(id),end=start+s.lengths[id];for(int j=start;j<end;j+=3){m[j]+=(float)dx;m[j+1]+=(float)dy;}}
  return new Arrangement(ModelScene.recenter(m,s.lengths,s.x,s.y),unplaced);
 }
 static double[] cross(double[] a,double[] b){return new double[]{a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};}
 static double dot(double[] a,double[] b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
 static double[] unit(double[] a){double len=Math.sqrt(dot(a,a));if(len<1e-10)return null;return new double[]{a[0]/len,a[1]/len,a[2]/len};}
 static double[] normal(float[] m,int i){double[] a={m[i+3]-m[i],m[i+4]-m[i+1],m[i+5]-m[i+2]},b={m[i+6]-m[i],m[i+7]-m[i+1],m[i+8]-m[i+2]};return cross(a,b);}
 static double projected(float[] m,int i,double[] up){return m[i]*up[0]+m[i+1]*up[1]+m[i+2]*up[2];}
 static double score(float[] m,double[] up){double lo=Double.POSITIVE_INFINITY,hi=Double.NEGATIVE_INFINITY;for(int i=0;i<m.length;i+=3){double z=projected(m,i,up);lo=Math.min(lo,z);hi=Math.max(hi,z);}double overhang=0,contact=0,area=0;int stride=Math.max(1,(m.length/9+29999)/30000)*9;for(int i=0;i<m.length;i+=stride){double[] n=normal(m,i);double a=Math.sqrt(dot(n,n));if(a<1e-10)continue;double vertical=dot(n,up)/a;area+=a;double z=Math.min(projected(m,i,up),Math.min(projected(m,i+3,up),projected(m,i+6,up)));if(vertical<-.707){if(z-lo<.1&&Math.max(projected(m,i,up),Math.max(projected(m,i+3,up),projected(m,i+6,up)))-lo<.1)contact+=a*-vertical;else overhang+=a*-vertical;}}return (overhang-contact*.22)/(Math.max(1,area))+.0005*(hi-lo);}
 static ModelScene orient(ModelScene s,int[] ids)throws IOException{ids=checked(s,ids);float[] out=s.mesh.clone();for(int id:ids){float[] part=s.part(id);ModelScene.Bounds old=new ModelScene.Bounds(part,0,part.length);ArrayList<double[]> candidates=new ArrayList<>();candidates.add(new double[]{0,0,1});candidates.add(new double[]{0,0,-1});candidates.add(new double[]{1,0,0});candidates.add(new double[]{-1,0,0});candidates.add(new double[]{0,1,0});candidates.add(new double[]{0,-1,0});int stride=Math.max(1,(part.length/9+3999)/4000)*9;ArrayList<double[]> normals=new ArrayList<>();for(int i=0;i<part.length;i+=stride){double[] n=normal(part,i);double a=dot(n,n);double[] u=unit(n);if(u!=null)normals.add(new double[]{-u[0],-u[1],-u[2],a});}normals.sort((a,b)->Double.compare(b[3],a[3]));for(double[] n:normals){boolean duplicate=false;for(double[] c:candidates)if(dot(c,n)>.995){duplicate=true;break;}if(!duplicate)candidates.add(new double[]{n[0],n[1],n[2]});if(candidates.size()>=18)break;}double[] best=candidates.get(0);double bestScore=score(part,best);for(int i=1;i<candidates.size();i++){double value=score(part,candidates.get(i));if(value<bestScore){bestScore=value;best=candidates.get(i);}}
 boolean rotate=best!=candidates.get(0);if(rotate){double[] ref=Math.abs(best[0])<.9?new double[]{1,0,0}:new double[]{0,1,0};double projection=dot(ref,best);double[] right=unit(new double[]{ref[0]-projection*best[0],ref[1]-projection*best[1],ref[2]-projection*best[2]});double[] forward=cross(best,right);for(int j=0;j<part.length;j+=3){double[] q={part[j]-old.mid[0],part[j+1]-old.mid[1],part[j+2]-old.mid[2]};part[j]=(float)dot(q,right);part[j+1]=(float)dot(q,forward);part[j+2]=(float)dot(q,best);}}
 // Always drop the part onto Z=0 after orientation, even when the best face was already up.
 ModelScene.Bounds fresh=new ModelScene.Bounds(part,0,part.length);int start=s.start(id);for(int j=0;j<part.length;j+=3){out[start+j]=part[j]+(float)(old.mid[0]-fresh.mid[0]);out[start+j+1]=part[j+1]+(float)(old.mid[1]-fresh.mid[1]);out[start+j+2]=part[j+2]-(float)(fresh.mid[2]-fresh.size[2]/2);}}
 return ModelScene.recenter(out,s.lengths,s.x,s.y);}
 static ModelScene append(ModelScene base,ModelScene extra)throws IOException{
 if(base.lengths.length+extra.lengths.length>100||(long)base.mesh.length+extra.mesh.length>ModelGeometry.LIMIT)throw new IOException("Слишком много объектов или треугольников");
 ModelScene.Bounds a=new ModelScene.Bounds(base.mesh,0,base.mesh.length),b=new ModelScene.Bounds(extra.mesh,0,extra.mesh.length);
 float[] result=Arrays.copyOf(base.mesh,base.mesh.length+extra.mesh.length);double dx=a.mid[0]+a.size[0]/2+5+b.size[0]/2-b.mid[0],dy=a.mid[1]-b.mid[1],dz=a.mid[2]-a.size[2]/2-b.mid[2]+b.size[2]/2;
 for(int j=0;j<extra.mesh.length;j+=3){int k=base.mesh.length+j;result[k]=extra.mesh[j]+(float)dx;result[k+1]=extra.mesh[j+1]+(float)dy;result[k+2]=extra.mesh[j+2]+(float)dz;}
 int[] ranges=Arrays.copyOf(base.lengths,base.lengths.length+extra.lengths.length);System.arraycopy(extra.lengths,0,ranges,base.lengths.length,extra.lengths.length);return ModelScene.recenter(result,ranges,base.x,base.y);}
 static ModelScene mirror(ModelScene s,int[] ids,int axis)throws IOException{ids=checked(s,ids);if(axis<0||axis>2)throw new IOException("Неверная ось");float[] out=s.mesh.clone();ModelScene.Bounds b=bounds(s,ids);for(int i:ids){int start=s.start(i),end=start+s.lengths[i];for(int k=start;k<end;k+=9){for(int v=0;v<3;v++)out[k+v*3+axis]=(float)(2*b.mid[axis]-out[k+v*3+axis]);for(int j=0;j<3;j++){float tmp=out[k+3+j];out[k+3+j]=out[k+6+j];out[k+6+j]=tmp;}}}return ModelScene.recenter(out,s.lengths,s.x,s.y);}
 static class VertexKey{final long x,y,z;VertexKey(float[] m,int i){x=Math.round(m[i]*10000d);y=Math.round(m[i+1]*10000d);z=Math.round(m[i+2]*10000d);}public int hashCode(){return Objects.hash(x,y,z);}public boolean equals(Object o){if(!(o instanceof VertexKey))return false;VertexKey v=(VertexKey)o;return x==v.x&&y==v.y&&z==v.z;}}
 static int root(int[] nodes,int i){while(nodes[i]!=i){nodes[i]=nodes[nodes[i]];i=nodes[i];}return i;}
 static ModelScene split(ModelScene s,int index)throws IOException{if(index<0||index>=s.lengths.length)throw new IOException("Выберите объект");int start=s.start(index),count=s.lengths[index]/9;if(count>250000)throw new IOException("Разделение: лимит 250 000 треугольников");int[] parents=new int[count];Map<VertexKey,Integer> vertices=new HashMap<>();for(int i=0;i<count;i++){parents[i]=i;for(int q=0;q<3;q++){VertexKey k=new VertexKey(s.mesh,start+i*9+q*3);Integer prev=vertices.putIfAbsent(k,i);if(prev!=null)parents[root(parents,i)]=root(parents,prev);}}LinkedHashMap<Integer,Integer> sizes=new LinkedHashMap<>();for(int i=0;i<count;i++){int r=root(parents,i);sizes.put(r,sizes.getOrDefault(r,0)+9);}if(sizes.size()<2)throw new IOException("Объект состоит из одной связной части");if(s.lengths.length+sizes.size()-1>100)throw new IOException("Слишком много отдельных частей");float[] out=s.mesh.clone();Map<Integer,Integer> offsets=new HashMap<>();int at=start;ArrayList<Integer> lengths=new ArrayList<>();for(int i=0;i<index;i++)lengths.add(s.lengths[i]);for(Map.Entry<Integer,Integer> e:sizes.entrySet()){offsets.put(e.getKey(),at);at+=e.getValue();lengths.add(e.getValue());}for(int i=index+1;i<s.lengths.length;i++)lengths.add(s.lengths[i]);for(int i=0;i<count;i++){int r=root(parents,i),off=offsets.get(r);System.arraycopy(s.mesh,start+i*9,out,off,9);offsets.put(r,off+9);}return new ModelScene(out,lengths.stream().mapToInt(Integer::intValue).toArray(),s.x,s.y);}
 static List<ModelScene> distribute(ModelScene s,double minX,double minY,double maxX,double maxY,double gap)throws IOException{
 List<List<Integer>> groups=new ArrayList<>();List<List<Rect>> occupied=new ArrayList<>();List<Rect> positions=new ArrayList<>(Collections.nCopies(s.lengths.length,null));Integer[] order=new Integer[s.lengths.length];for(int i=0;i<order.length;i++)order[i]=i;Arrays.sort(order,(a,b)->{ModelScene.Bounds aa=s.bounds(a),bb=s.bounds(b);return Double.compare((double)bb.size[0]*bb.size[1],(double)aa.size[0]*aa.size[1]);});
 for(int id:order){ModelScene.Bounds b=s.bounds(id);double w=b.size[0],h=b.size[1];if(w+2*gap>maxX-minX||h+2*gap>maxY-minY)throw new IOException("Объект "+(id+1)+" больше доступного стола");Rect pos=null;int plate=0;for(;plate<groups.size();plate++){List<Rect> taken=occupied.get(plate);TreeSet<Double> xs=new TreeSet<>(),ys=new TreeSet<>();xs.add(minX+gap);ys.add(minY+gap);for(Rect r:taken){xs.add(r.x+r.w+gap);ys.add(r.y+r.h+gap);}outer:for(double y:ys)for(double x:xs){if(x+w>maxX-gap+.001||y+h>maxY-gap+.001)continue;Rect candidate=new Rect(x,y,w,h);boolean fit=true;for(Rect r:taken)if(candidate.collides(r,gap)){fit=false;break;}if(fit){pos=candidate;break outer;}}if(pos!=null)break;}if(pos==null){if(groups.size()>=12)throw new IOException("Требуется более 12 столов");groups.add(new ArrayList<>());occupied.add(new ArrayList<>());pos=new Rect(minX+gap,minY+gap,w,h);}groups.get(plate).add(id);occupied.get(plate).add(pos);positions.set(id,pos);}
 List<ModelScene> out=new ArrayList<>();for(List<Integer> group:groups){Collections.sort(group);int n=0;for(int id:group)n+=s.lengths[id];float[] m=new float[n];int[] lens=new int[group.size()];int at=0,k=0;for(int id:group){ModelScene.Bounds b=s.bounds(id);Rect r=positions.get(id);int start=s.start(id);for(int p=0;p<s.lengths[id];p+=3){m[at+p]=(float)(s.mesh[start+p]-b.mid[0]+r.x+r.w/2);m[at+p+1]=(float)(s.mesh[start+p+1]-b.mid[1]+r.y+r.h/2);m[at+p+2]=(float)(s.mesh[start+p+2]-b.mid[2]+b.size[2]/2);}lens[k++]=s.lengths[id];at+=s.lengths[id];}out.add(ModelScene.recenter(m,lens,0,0));}return out;}
}
