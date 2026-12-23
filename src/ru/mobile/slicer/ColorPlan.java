package ru.mobile.slicer;
import java.util.*;import org.json.*;
final class ColorPlan {
 final String[] colors,materials;final int[] rgb;
 ColorPlan(int n){colors=new String[n];materials=new String[n];rgb=new int[n];Arrays.fill(rgb,-1);}
 static ColorPlan read(JSONObject s,int n){ColorPlan p=new ColorPlan(n);JSONArray a=s.optJSONArray("objectColors");if(a==null||a.length()!=n)return p;for(int i=0;i<n;i++){JSONObject q=a.optJSONObject(i);if(q==null)continue;String c=q.optString("color"),m=q.optString("material");if(valid(c,m)){p.colors[i]=c.toUpperCase(Locale.ROOT);p.materials[i]=m;p.rgb[i]=Integer.parseInt(c,16);}}return p;}
 static boolean valid(String c,String m){return c!=null&&c.matches("[0-9a-fA-F]{6}")&&Arrays.asList("PLA","PETG","ABS","ASA","TPU").contains(m);}
 boolean any(){for(String c:colors)if(c!=null)return true;return false;}
 void assign(int[] ids,String c,String material){if(c!=null&&!valid(c,material))throw new IllegalArgumentException("Цвет или материал");for(int i:ids){if(i<0||i>=colors.length)throw new IllegalArgumentException("Объект");colors[i]=c;materials[i]=c==null?null:material;rgb[i]=c==null?-1:Integer.parseInt(c,16);}}
 ColorPlan remap(int count,int mode,int selected,int[] removed){ColorPlan out=new ColorPlan(count);if(mode==4){HashSet<Integer> gone=new HashSet<>();for(int id:removed)gone.add(id);int j=0;for(int i=0;i<colors.length&&j<count;i++)if(!gone.contains(i)){out.copyFrom(j++,this,i);}}else if(mode==7){int extra=count-colors.length;for(int i=0,j=0;i<colors.length&&j<count;i++){out.copyFrom(j++,this,i);if(i==selected)for(int k=0;k<extra&&j<count;k++)out.copyFrom(j++,this,i);}}else{for(int i=0;i<Math.min(count,colors.length);i++)out.copyFrom(i,this,i);if(mode==3||mode==9)for(int i=colors.length;i<count;i++)out.copyFrom(i,this,selected);}return out;}
 void copyFrom(int target,ColorPlan source,int index){if(index<0||index>=source.colors.length)return;colors[target]=source.colors[index];materials[target]=source.materials[index];rgb[target]=source.rgb[index];}
 JSONArray json()throws JSONException{JSONArray a=new JSONArray();for(int i=0;i<colors.length;i++)a.put(colors[i]==null?JSONObject.NULL:new JSONObject().put("color",colors[i]).put("material",materials[i]));return a;}
 int rgb(int i){if(i<0||i>=colors.length||colors[i]==null)return -1;return rgb[i];}
}
