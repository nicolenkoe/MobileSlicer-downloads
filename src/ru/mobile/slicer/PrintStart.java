package ru.mobile.slicer;

import java.io.*;
import java.security.*;
import java.security.cert.*;
import java.util.*;
import java.util.concurrent.*;
import javax.net.ssl.*;
import org.eclipse.paho.client.mqttv3.*;
import org.eclipse.paho.client.mqttv3.persist.MemoryPersistence;
import org.json.*;

final class PrintStart {
    // The H2C catalogue identifies these two codes as manual task cancellation.
    private static boolean cancelledCode(long code){return code==0x0500400EL||code==0x0300400CL;}
    static String blockReason(PrinterStatus status) {
        String state=status.report.optString("gcode_state","");
        if(!(state.equalsIgnoreCase("IDLE")||state.equalsIgnoreCase("FINISH")||state.equalsIgnoreCase("FAILED")))
            return "Состояние: "+(state.isEmpty()?"не получено":state);
        if(state.equalsIgnoreCase("FAILED")&&(!status.report.has("print_error")||status.report.isNull("print_error")))return "Задание прервано; подтверждение причины не получено";
        long error=status.report.optLong("print_error",state.equalsIgnoreCase("FAILED")?-1:0);
        if(error!=0&&!cancelledCode(error))return String.format(Locale.ROOT,"Ошибка принтера: %08X. Состояние: %s",error,state);
        JSONArray hms=status.report.optJSONArray("hms");
        if(hms!=null)for(int i=0;i<hms.length();i++){
            JSONObject item=hms.optJSONObject(i);
            if(item==null||!item.has("code"))return "Принтер сообщил неизвестное предупреждение";
            long code=item.optLong("code",-1);
            // H2C 31B: Bambu Studio's catalogue contains this precise entry with
            // an empty description; HMSPanel deliberately omits those entries.
            // Do not generalize to other codes or bypass the firmware's own checks.
            if(item.optLong("attr",-1)==0x05000600L && code==0x000200A0L)continue;
            long level=code>>>16;
            if(level!=3&&level!=4)return String.format(Locale.ROOT,"Активное предупреждение HMS: %08X-%08X",item.optLong("attr",0),code);
        }
        // FAILED may represent a manually cancelled task. The user still confirms the empty
        // plate and ready screen before the next command; busy states and hardware errors block.
        return null;
    }
    static boolean idle(PrinterStatus status){return blockReason(status)==null;}
    static boolean supportedTray(PrinterStatus.Tray t,String material) {
        if(!Boolean.TRUE.equals(t.present)||t.physical<0||!material.equalsIgnoreCase(t.type))return false;
        try{int a=Integer.parseInt(t.ams),s=Integer.parseInt(t.slot);return (a>=0&&a<16&&s>=0&&s<4)||(a>=128&&a<254&&s==0);}catch(Exception e){return false;}
    }
    static boolean compatibleSide(PrinterStatus.Tray t,int extruder){return t.physical==(extruder==2?0:1);}
    static boolean sameTray(PrinterStatus st,PrinterStatus.Tray selected,String material,int extruder){
        for(PrinterStatus.Tray t:st.trays())if(t.ams.equals(selected.ams)&&t.slot.equals(selected.slot)&&supportedTray(t,material)&&compatibleSide(t,extruder))return true;
        return false;
    }
    static boolean safeStoredName(String name){return name!=null&&name.matches("[A-Za-z0-9][A-Za-z0-9._ -]{0,120}\\.gcode\\.3mf")&&!name.contains("..");}
    static JSONObject payload(String remote,String label,String seq,String md5,PrinterStatus.Tray tray)throws JSONException {
        if(remote==null||!remote.matches("[A-Za-z0-9][A-Za-z0-9_]{0,63}_[0-9]+\\.gcode\\.3mf"))throw new IllegalArgumentException("Неизвестный путь задания");
        return storedPayload(remote,label,seq,md5,tray);
    }
    static JSONObject storedPayload(String remote,String label,String seq,String md5,PrinterStatus.Tray tray)throws JSONException{
        if(!safeStoredName(remote))throw new IllegalArgumentException("Неподдерживаемое имя задания");
        String encoded;try{encoded=new java.net.URI("ftp","","/"+remote,null).toASCIIString();}catch(Exception e){throw new IllegalArgumentException("Имя файла");}
        int ams=Integer.parseInt(tray.ams),slot=Integer.parseInt(tray.slot),index=ams>=128?ams+slot:ams*4+slot;
        return new JSONObject().put("print",new JSONObject()
            .put("sequence_id",seq).put("command","project_file").put("param","Metadata/plate_1.gcode")
            .put("url",encoded).put("subtask_name",label).put("md5",md5)
            .put("bed_leveling",true).put("flow_cali",false).put("vibration_cali",false)
            .put("layer_inspect",false).put("timelapse",false).put("use_ams",true)
            .put("ams_mapping",new JSONArray().put(index))
            .put("ams_mapping2",new JSONArray().put(new JSONObject().put("ams_id",ams).put("slot_id",slot)))
            .put("profile_id","0").put("project_id","0").put("subtask_id","0").put("task_id","0"));
    }
    static boolean jobStarted(JSONObject p,String remote,String label){
        String state=p.optString("gcode_state","");
        if(!state.equalsIgnoreCase("PREPARE")&&!state.equalsIgnoreCase("RUNNING"))return false;
        String file=p.optString("gcode_file",""),task=p.optString("subtask_name","");
        return file.equals(remote)||file.endsWith("/"+remote)||task.equals(remote)||task.equals(remote.replace(".gcode.3mf",""))||(!label.isEmpty()&&task.equals(label));
    }
    static String md5(File file)throws Exception{
        MessageDigest d=MessageDigest.getInstance("MD5");try(InputStream in=new FileInputStream(file)){byte[] b=new byte[65536];int n;while((n=in.read(b))!=-1)d.update(b,0,n);}StringBuilder sb=new StringBuilder();for(byte k:d.digest())sb.append(String.format(Locale.ROOT,"%02x",k&255));return sb.toString();
    }
    // Returns an acknowledgement, not proof that the printer has actually started.
    static String send(String ip,String serial,String secret,String pin,File file,String remote,String label,PrinterStatus.Tray tray)throws Exception{return sendInternal(ip,serial,secret,pin,file,remote,label,tray,false);}
    static String sendStored(String ip,String serial,String secret,String pin,File file,String remote,String label,PrinterStatus.Tray tray)throws Exception{return sendInternal(ip,serial,secret,pin,file,remote,label,tray,true);}
    private static String sendInternal(String ip,String serial,String secret,String pin,File file,String remote,String label,PrinterStatus.Tray tray,boolean stored)throws Exception{
        LanTransfer.checkIp(ip);if(!serial.matches("[A-Za-z0-9]{6,40}"))throw new IOException("Проверьте серийный номер");
        SSLContext ssl=SSLContext.getInstance("TLS");ssl.init(null,new TrustManager[]{new X509TrustManager(){
            public X509Certificate[] getAcceptedIssuers(){return new X509Certificate[0];}
            public void checkClientTrusted(X509Certificate[] c,String a)throws CertificateException{throw new CertificateException();}
            public void checkServerTrusted(X509Certificate[] c,String a)throws CertificateException{try{if(c.length==0||!LanTransfer.fingerprint(c[0]).equals(pin))throw new CertificateException("Сертификат принтера изменился");}catch(Exception e){throw new CertificateException(e);}}
        }},null);
        String base="device/"+serial,topic=base+"/report",seq=Long.toString(System.currentTimeMillis());
        MqttClient client=new MqttClient("ssl://"+ip+":8883","mobile-print-"+UUID.randomUUID().toString().substring(0,12),new MemoryPersistence());
        MqttConnectOptions opts=new MqttConnectOptions();opts.setUserName("bblp");opts.setPassword(secret.toCharArray());opts.setSocketFactory(ssl.getSocketFactory());opts.setHttpsHostnameVerificationEnabled(false);opts.setCleanSession(true);opts.setConnectionTimeout(8);opts.setKeepAliveInterval(20);opts.setAutomaticReconnect(false);
        CountDownLatch done=new CountDownLatch(1),started=new CountDownLatch(1);final JSONObject[] reply={null};final JSONObject snapshot=new JSONObject();
        client.setCallback(new MqttCallback(){public void connectionLost(Throwable t){done.countDown();}public void deliveryComplete(IMqttDeliveryToken t){}public void messageArrived(String t,MqttMessage m){if(!topic.equals(t)||m.getPayload().length>1024*1024)return;try{JSONObject p=new JSONObject(new String(m.getPayload(),java.nio.charset.StandardCharsets.UTF_8)).optJSONObject("print");if(p==null||m.isRetained())return;if(seq.equals(p.optString("sequence_id"))&&"project_file".equals(p.optString("command"))){reply[0]=p;done.countDown();}
                else if(p.optString("command","").isEmpty()||"push_status".equals(p.optString("command"))){synchronized(snapshot){PrinterStatus.merge(snapshot,p);if(jobStarted(snapshot,remote,label))started.countDown();}}}catch(Exception ignored){}}});
        try{client.connect(opts);client.subscribe(topic,1);
            JSONObject p=stored?storedPayload(remote,label,seq,md5(file),tray):payload(remote,label,seq,md5(file),tray);
            client.publish(base+"/request",p.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8),0,false);
            done.await(10,TimeUnit.SECONDS);
            JSONObject ack=reply[0];String result=ack==null?"":ack.optString("result","");
            String details=ack==null?"":ack.optString("reason",ack.optString("err_code",ack.optString("error_code","")));
            if(result.equalsIgnoreCase("fail")||result.equalsIgnoreCase("error"))return "Принтер отклонил команду. Файл на USB. "+details;
            if(started.getCount()!=0&&client.isConnected()){JSONObject query=new JSONObject().put("pushing",new JSONObject().put("sequence_id",Long.toString(System.currentTimeMillis()+1)).put("command","pushall"));client.publish(base+"/request",query.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8),0,false);}
            if(started.await(15,TimeUnit.SECONDS))return "Принтер начал подготовку или печать выбранной модели.";
            String state; synchronized(snapshot){state=snapshot.optString("gcode_state","не получено");}
            return "Запуск не подтверждён. Состояние: "+state+". Ответ: "+(result.isEmpty()?"без результата":result)+(details.isEmpty()?"":" · "+details)+". Проверьте экран принтера; не повторяйте отправку, пока не убедитесь, что печать не началась.";
        }finally{try{if(client.isConnected())client.disconnect(500);}catch(Exception ignored){}try{client.close();}catch(Exception ignored){}}
    }
}
