package ru.mobile.slicer;
import java.util.*;
/** A single selected printer may have independent, explicitly armed one-shot dryer rules. */
final class DryRuleBook<T> {
 private String target="";
 private final LinkedHashMap<String,T> entries=new LinkedHashMap<>();
 void select(String printer){if(!Objects.equals(target,printer)){entries.clear();target=printer;}}
 void arm(String id,T value){if(id==null||id.isEmpty()||value==null)throw new IllegalArgumentException("Invalid dryer rule");entries.put(id,value);}
 void cancel(String id){entries.remove(id);}
 void clear(){entries.clear();}
 List<T> values(){return new ArrayList<>(entries.values());}
 Set<String> ids(){return Collections.unmodifiableSet(new LinkedHashSet<>(entries.keySet()));}
}
