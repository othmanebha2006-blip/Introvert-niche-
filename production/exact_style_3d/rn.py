import bpy,sys,time,addon_utils
addon_utils.enable('cycles');a=sys.argv;S='/tmp/claude-0/s/273458668098/scratchpad/b/'
bpy.ops.wm.open_mainfile(filepath=S+'scene.blend');s=bpy.context.scene;s.render.threads_mode='FIXED';s.render.threads=int(a[4]) if len(a)>4 else 4
s.render.resolution_percentage=int(a[2]);s.cycles.samples=int(a[3]);s.render.use_persistent_data=True
for f in a[1].split(','):
    t=time.time();s.frame_set(int(f));s.render.filepath=S+f'o/t{int(f):04d}.png';bpy.ops.render.render(write_still=True);print('F',f,round(time.time()-t,1),flush=True)
