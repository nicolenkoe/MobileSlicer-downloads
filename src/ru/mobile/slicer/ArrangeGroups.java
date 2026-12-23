package ru.mobile.slicer;
import java.io.*;import java.util.*;
/** Conservative placement: touching/overlapping colored components are kept as a rigid assembly. */
final class ArrangeGroups {
 static boolean linked(ModelScene.Bounds a,ModelScene.Bounds b){
  double ox=(a.size[0]+b.size[0])/2-Math.abs(a.mid[0]-b.mid[0]),oy=(a.size[1]+b.size[1])/2-Math.abs(a.mid[1]-b.mid[1]);
  double oz=(a.size[2]+b.size[2])/2-Math.abs(a.mid[2]-b.mid[2]);
  return ox>=-.15&&oy>=-.15&&oz>=-.15&&((ox>.02&&oy>.02)||(ox>.02&&oz>.02)||(oy>.02&&oz>.02));
 }
 static SceneTools.Arrangement arrange(ModelScene s,int[] ids,ColorPlan colors,double minX,double minY,double maxX,double maxY,double gap)throws IOException{
  ids=SceneTools.checked(s,ids);int n=s.lengths.length;int[] parent=new int[n];ModelScene.Bounds[] bounds=new ModelScene.Bounds[n];
  for(int i=0;i<n;i++){parent[i]=i;bounds[i]=s.bounds(i);}
  for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)if(colors.rgb(i)>=0&&colors.rgb(j)>=0&&linked(bounds[i],bounds[j]))parent[SceneTools.root(parent,j)]=SceneTools.root(parent,i);
  LinkedHashMap<Integer,List<Integer>> groups=new LinkedHashMap<>();for(int i=0;i<n;i++)groups.computeIfAbsent(SceneTools.root(parent,i),k->new ArrayList<>()).add(i);
  if(groups.size()==n)return SceneTools.arrange(s,ids,minX,minY,maxX,maxY,gap);
  HashSet<Integer> selected=new HashSet<>();for(int id:ids)selected.add(id);
  float[] combined=new float[s.mesh.length];int[] sizes=new int[groups.size()],offsets=new int[n];ArrayList<Integer> arranged=new ArrayList<>();int g=0,at=0;
  for(List<Integer> members:groups.values()){boolean choose=false;for(int id:members){offsets[id]=at;System.arraycopy(s.mesh,s.start(id),combined,at,s.lengths[id]);at+=s.lengths[id];sizes[g]+=s.lengths[id];choose|=selected.contains(id);}if(choose)arranged.add(g);g++;}
  SceneTools.Arrangement a=SceneTools.arrange(new ModelScene(combined,sizes,s.x,s.y),arranged.stream().mapToInt(Integer::intValue).toArray(),minX,minY,maxX,maxY,gap);
  float[] restored=new float[s.mesh.length];for(int id=0;id<n;id++)System.arraycopy(a.scene.mesh,offsets[id],restored,s.start(id),s.lengths[id]);
  return new SceneTools.Arrangement(new ModelScene(restored,s.lengths,a.scene.x,a.scene.y),a.unplaced);
 }
}
