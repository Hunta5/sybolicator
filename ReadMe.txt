dwarfdump --uuid IMQATester.app.dSYM

dwarfdump --uuid /Users/huntapark/Desktop/dysm\ inspect/IMQATester.app/IMQATester

查看app和dysm 是否一致


Bug.txt 里添加你要符号化的内容

执行命令行

python3 symbolicate.py --dsym ./IMQATester.app.dSYM