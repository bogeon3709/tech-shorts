import sys
from PIL import Image
ims=[Image.open(p) for p in sys.argv[2:]]
w,h=ims[0].size
o=Image.new('RGB',(w*len(ims)+10*(len(ims)-1),h))
for i,im in enumerate(ims): o.paste(im.convert('RGB'),(i*(w+10),0))
o.save(sys.argv[1])
