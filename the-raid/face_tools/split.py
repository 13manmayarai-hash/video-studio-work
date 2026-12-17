from PIL import Image
im=Image.open('/mnt/project-files/videos/fake-cbi-1987/assets/singh_ref/head_8views.png').convert('RGB')
B=[12,290,548,815,1085,1340,1620,1883,2160]
for i in range(8):
    im.crop((B[i],140,B[i+1],580)).save('v%d.png'%i)
