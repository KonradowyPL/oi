#!/bin/fish

 for inFile in /home/konradowy/Projects/rpk-paczka/tests/in/*
    set outFile (string replace "/tests/in/" "/tests/out/" -- (string replace ".in" ".out" $inFile))
    echo $inFile
    begin
        cat $inFile
        cat $outFile
        python main.py < $inFile
end | /home/konradowy/Projects/rpk-paczka/chk
end

exit

begin
        cat /home/konradowy/Projects/rpk-paczka/tests/in/rpk0g.in
        cat /home/konradowy/Projects/rpk-paczka/tests/out/rpk0g.out
        python main.py < /home/konradowy/Projects/rpk-paczka/tests/in/rpk0g.in
end | /home/konradowy/Projects/rpk-paczka/chk

echo $status