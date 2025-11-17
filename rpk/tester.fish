#!/bin/fish

#!/bin/fish

for inFile in /home/konradowy/Projects/rpk-paczka/tests/in/*
    set outFile (string replace "/tests/in/" "/tests/out/" -- (string replace ".in" ".out" $inFile))
    echo "Processing: $inFile"

    # Run a.out with time & memory measurement, preserving the pipeline to chk
    begin
        cat $inFile
        cat $outFile
        /usr/bin/time -f "%M" ./a.out < $inFile
    end | /home/konradowy/Projects/rpk-paczka/chk

    # Exit if chk reports failure
    if test $status -ne 0
        echo "Error processing $inFile"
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