
import bpy,time,os,addon_utils,sys
addon_utils.enable('cycles');S='/tmp/claude-0/s/273458668098/scratchpad/b/'
bpy.ops.wm.open_mainfile(filepath=S+'scene.blend');s=bpy.context.scene;c=s.cycles;s.render.use_persistent_data=True
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;c.max_bounces=3;c.diffuse_bounces=1;c.glossy_bounces=2;c.denoising_prefilter='FAST';c.denoising_quality='BALANCED';c.samples=5
s.render.image_settings.file_format='PNG';s.render.image_settings.compression=30
L=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else list(range(0,900,2))+list(range(1,900,2))
for h in L:
    o=S+f'r60/{h:04d}.png'
    if os.path.exists(o):continue
    t=time.time();s.frame_set(h//2,subframe=(h%2)/2);c.seed=h*7+1;s.render.filepath=S+'r60_tmp.png';bpy.ops.render.render(write_still=True);os.replace(S+'r60_tmp.png',o);print('H',h,round(time.time()-t,1),flush=True)
