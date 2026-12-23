package ru.mobile.slicer;
import java.io.IOException;
final class SettingRules {
 static final class Rule {
  final double min,max;final boolean integer;final String title;
  Rule(double a,double b,boolean integer,String title){min=a;max=b;this.integer=integer;this.title=title;}
  String validate(String text)throws IOException{String v=text.trim().replace(',','.');try{double n=Double.parseDouble(v);if(!Double.isFinite(n)||n<min||n>max||(integer&&n!=Math.rint(n)))throw new NumberFormatException();return java.math.BigDecimal.valueOf(n).stripTrailingZeros().toPlainString();}catch(Exception e){throw new IOException(title+": "+(integer?"целое число ":"")+min+"–"+max);}}
 }
 static Rule get(String key){if(key.startsWith("preset:"))key=key.substring(key.lastIndexOf(':')+1);
 switch(key){
 case "hotend":return new Rule(180,300,true,"Температура сопла");case "bed":return new Rule(30,110,true,"Температура стола");case "speed":return new Rule(10,300,false,"Скорость внешней стенки");
 case "layer":return new Rule(.08,.28,false,"Высота слоя");case "walls":return new Rule(1,10,true,"Стенки");case "infill":return new Rule(0,100,false,"Заполнение");case "topLayers":return new Rule(0,20,true,"Верхние слои");case "bottomLayers":return new Rule(0,20,true,"Нижние слои");
 case "skirtLoops":return new Rule(1,10,true,"Контуры юбки");case "skirtDistance":return new Rule(0,20,false,"Отступ юбки");case "brimWidth":return new Rule(1,30,false,"Ширина каймы");case "brimGap":return new Rule(0,1,false,"Зазор каймы");
 case "infillAngle":return new Rule(0,360,false,"Угол заполнения");case "supportAngle":return new Rule(0,90,false,"Угол нависания");case "supportGap":return new Rule(0,1,false,"Зазор поддержек");case "supportXY":return new Rule(0,2,false,"Зазор XY");
 case "innerSpeed":return new Rule(10,300,false,"Скорость внутренних стенок");case "fillSpeed":return new Rule(10,300,false,"Скорость заполнения");case "firstSpeed":return new Rule(5,100,false,"Скорость первого слоя");default:return null;
 }}
}
