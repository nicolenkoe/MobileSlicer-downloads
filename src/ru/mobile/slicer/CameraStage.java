package ru.mobile.slicer;

import android.content.Context;
import android.graphics.Matrix;
import android.view.GestureDetector;
import android.view.MotionEvent;
import android.view.ScaleGestureDetector;
import android.view.TextureView;
import android.view.View;
import android.widget.FrameLayout;
import android.widget.ImageView;

/** Video/JPEG stage: keep aspect ratio, tap expands, pinch zooms around the fingers. */
final class CameraStage extends FrameLayout {
 private View content;
 private float scale=1f, tx, ty, lastX, lastY;
 private int videoW=16, videoH=9;
 private boolean dragging;
 private boolean cover;
 private final ScaleGestureDetector scaler;
 private final GestureDetector taps;
 private Runnable onTapExpand;

 CameraStage(Context context){
  super(context);
  setBackgroundColor(0xFF111111);
  setClickable(true);
  setClipChildren(true);
  scaler=new ScaleGestureDetector(context,new ScaleGestureDetector.SimpleOnScaleGestureListener(){
   public boolean onScale(ScaleGestureDetector d){
    zoomTo(scale*d.getScaleFactor(), d.getFocusX(), d.getFocusY());
    return true;
   }
  });
  taps=new GestureDetector(context,new GestureDetector.SimpleOnGestureListener(){
   public boolean onSingleTapConfirmed(MotionEvent e){
    if(scale<=1.05f&&onTapExpand!=null){onTapExpand.run();return true;}
    return false;
   }
   public boolean onDoubleTap(MotionEvent e){
    if(scale>1.05f){resetZoom();return true;}
    zoomTo(2.5f, e.getX(), e.getY());
    return true;
   }
  });
 }

 void bind(View view,Runnable expand){
  removeAllViews();
  content=view;
  onTapExpand=expand;
  addView(view,new LayoutParams(LayoutParams.MATCH_PARENT,LayoutParams.MATCH_PARENT));
  resetZoom();
 }

 void setExpandAction(Runnable expand){onTapExpand=expand;}

 void setCover(boolean fill){
  if(cover==fill)return;
  cover=fill;
  requestLayout();
 }

 void setVideoSize(int w,int h){
  if(w<=0||h<=0)return;
  if(videoW==w&&videoH==h)return;
  videoW=w; videoH=h;
  requestLayout();
 }

 void resetZoom(){scale=1f;tx=ty=0;apply();}

 private void zoomTo(float next,float focusX,float focusY){
  next=Math.max(1f,Math.min(6f,next));
  if(scale<=0f)scale=1f;
  float localX=focusX-(content==null?0:content.getLeft());
  float localY=focusY-(content==null?0:content.getTop());
  float factor=next/scale;
  tx=localX-(localX-tx)*factor;
  ty=localY-(localY-ty)*factor;
  scale=next;
  clamp();
  apply();
 }

 private void clamp(){
  if(scale<=1.01f){scale=1f;tx=ty=0;return;}
  int cw=content==null?getWidth():Math.max(1,content.getWidth());
  int ch=content==null?getHeight():Math.max(1,content.getHeight());
  float minX=cw*(1f-scale), minY=ch*(1f-scale);
  if(tx>0)tx=0; if(tx<minX)tx=minX;
  if(ty>0)ty=0; if(ty<minY)ty=minY;
 }

 private void apply(){
  if(content==null)return;
  if(content instanceof TextureView){
   Matrix m=new Matrix();
   m.setScale(scale,scale);
   m.postTranslate(tx,ty);
   ((TextureView)content).setTransform(m);
   ((TextureView)content).invalidate();
  }else{
   content.setPivotX(0f);
   content.setPivotY(0f);
   content.setScaleX(scale);
   content.setScaleY(scale);
   content.setTranslationX(tx);
   content.setTranslationY(ty);
   if(content instanceof ImageView)((ImageView)content).setScaleType(cover?ImageView.ScaleType.CENTER_CROP:ImageView.ScaleType.FIT_CENTER);
  }
 }

 private void fitContent(){
  if(content==null)return;
  int vw=getWidth(), vh=getHeight();
  if(vw<=0||vh<=0)return;
  int cw=vw, ch=vh;
  if(videoW>0&&videoH>0){
   float videoAspect=videoW/(float)videoH;
   float viewAspect=vw/(float)vh;
   if(cover){
    if(viewAspect>videoAspect){ cw=vw; ch=Math.max(1,Math.round(vw/videoAspect)); }
    else { ch=vh; cw=Math.max(1,Math.round(vh*videoAspect)); }
   }else{
    if(viewAspect>videoAspect){ ch=vh; cw=Math.max(1,Math.round(vh*videoAspect)); }
    else { cw=vw; ch=Math.max(1,Math.round(vw/videoAspect)); }
   }
  }
  int left=(vw-cw)/2, top=(vh-ch)/2;
  content.layout(left, top, left+cw, top+ch);
 }

 @Override protected void onLayout(boolean changed,int left,int top,int right,int bottom){
  fitContent();
 }

 @Override public boolean onInterceptTouchEvent(MotionEvent e){return true;}

 @Override public boolean onTouchEvent(MotionEvent e){
  getParent().requestDisallowInterceptTouchEvent(true);
  scaler.onTouchEvent(e);
  taps.onTouchEvent(e);
  int action=e.getActionMasked();
  if(action==MotionEvent.ACTION_DOWN){lastX=e.getX();lastY=e.getY();dragging=scale>1.05f;}
  else if(action==MotionEvent.ACTION_MOVE&&dragging&&!scaler.isInProgress()&&e.getPointerCount()==1){
   tx+=e.getX()-lastX; ty+=e.getY()-lastY; lastX=e.getX(); lastY=e.getY(); clamp(); apply();
  }else if(action==MotionEvent.ACTION_UP||action==MotionEvent.ACTION_CANCEL){dragging=false;}
  return true;
 }

 @Override protected void onSizeChanged(int w,int h,int oldw,int oldh){
  super.onSizeChanged(w,h,oldw,oldh);
  if(oldw>0&&oldh>0&&scale>1.01f){tx*=(float)w/oldw; ty*=(float)h/oldh;}
  clamp();
  apply();
 }
}
