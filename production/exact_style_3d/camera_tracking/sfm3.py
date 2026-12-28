import pycolmap,cv2,numpy as np,os,shutil,sys,time
S=sys.argv[1];a,b=int(sys.argv[2]),int(sys.argv[3]);o=S+'/sf/'+sys.argv[4];shutil.rmtree(o,ignore_errors=True);os.makedirs(o+'/i');os.makedirs(o+'/m')
L=sorted(set(list(range(286,400,2))+list(range(400,456,5))))
for i in L:
    im=cv2.imread(f'{S}/f/{i:04d}.jpg');cv2.imwrite(f'{o}/i/{i:04d}.jpg',im,[1,97])
    m=np.full(im.shape[:2],255,np.uint8);m[755:800,105:480]=0;m[980:1012,5:135]=0
    if i<=151:m[465:558,0:172]=0
    else:m[770:868,408:576]=0
    B,G,R=[im[...,k].astype(int) for k in range(3)]
    sea=((B>120)&(B>R+8)&(G>85)).astype(np.uint8);sea=cv2.morphologyEx(sea,cv2.MORPH_OPEN,np.ones((9,9)));ppl=((R>G*2.0)&(R>60)&(B<R*.75)).astype(np.uint8);ppl=cv2.morphologyEx(ppl,cv2.MORPH_OPEN,np.ones((5,5)))
    m[cv2.dilate(sea,np.ones((5,5)))>0]=0;m[cv2.dilate(ppl,np.ones((23,17)))>0]=0
    cv2.imwrite(f'{o}/m/{i:04d}.jpg.png',m)
t=time.time();db=o+'/d.db'
r=pycolmap.ImageReaderOptions();r.camera_model='SIMPLE_PINHOLE';r.mask_path=o+'/m';r.camera_params='1008.743,288,512'
fe=pycolmap.FeatureExtractionOptions();fe.sift.max_num_features=5000;fe.sift.peak_threshold=0.0025;fe.num_threads=4;fe.use_gpu=False
pycolmap.extract_features(db,o+'/i',camera_mode=pycolmap.CameraMode.SINGLE,reader_options=r,extraction_options=fe)
p=pycolmap.SequentialPairingOptions();p.overlap=14;p.quadratic_overlap=True
fm=pycolmap.FeatureMatchingOptions();fm.use_gpu=False
pycolmap.match_sequential(db,pairing_options=p,matching_options=fm);print('match',time.time()-t,flush=True)
op=pycolmap.IncrementalPipelineOptions();op.ba_refine_focal_length=False;op.min_model_size=10;op.ba_global_frames_ratio=1.4;op.ba_global_points_ratio=1.4
R=pycolmap.incremental_mapping(db,o+'/i',o,options=op)
for k,x in R.items():print(k,x.summary(),[c.params.tolist() for c in x.cameras.values()])
print('t',time.time()-t)
