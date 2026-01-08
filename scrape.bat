rmdir frames/*.*
ffmpeg -i "D:\Videos\Father & Son in Dorenfall\Video 101\2025-03-09 21-03-29.mp4" -vf "fps=1,crop=388:52:233:0,eq=contrast=2:brightness=0.1" frames/frame_%%04d.png
pause