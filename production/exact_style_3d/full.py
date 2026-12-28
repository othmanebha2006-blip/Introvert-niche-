import bpy,sys,time,os,addon_utils
addon_utils.enable('cycles');k,n=int(sys.argv[1]),int(sys.argv[2]);S='/tmp/claude-0/s/273458668098/scratchpad/b/'
bpy.ops.wm.open_mainfile(filepath=S+'scene.blend');s=bpy.context.scene;s.render.threads_mode='FIXED';s.render.threads=4//n;c=s.cycles;c.samples=7;c.max_bounces=3;c.diffuse_bounces=1;c.glossy_bounces=2;c.denoising_prefilter='FAST';c.denoising_quality='BALANCED';s.render.use_persistent_data=True;s.render.resolution_percentage=100
N=450;a,b=N*k//n,N*(k+1)//n
if n==2:a,b=((0,215),(215,450))[k]
for f in range(a,b):
    p=S+f'r/{f:04d}.png'
    if os.path.exists(p):continue
    t=time.time();s.frame_set(f);s.render.filepath=S+f'r/tmp{k}.png';bpy.ops.render.render(write_still=True);os.replace(S+f'r/tmp{k}.png',p);print('F',f,round(time.time()-t,1),flush=True)
