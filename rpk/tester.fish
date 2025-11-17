#!/bin/fish

 for inFile in /home/konradowy/Projects/rpk-paczka/tests/in/*
    set outFile (string replace "/tests/in/" "/tests/out/" -- (string replace ".in" ".out" $inFile))
    echo $inFile
    begin
        cat $inFile
        cat $outFile
        # python main.py < $inFile
        # python rpk.py < $inFile
        ./a.out < $inFile
end | /home/konradowy/Projects/rpk-paczka/chk

if test $status -ne 0
        echo "Error processing $f"
        break
end
end

exit

begin
        cat /home/konradowy/Projects/rpk-paczka/tests/in/rpk0b.in
        cat /home/konradowy/Projects/rpk-paczka/tests/out/rpk0b.out
        python main.py < /home/konradowy/Projects/rpk-paczka/tests/in/rpk0b.in
end | /home/konradowy/Projects/rpk-paczka/chk

echo $status