#!/bin/fish

 for inFile in ./testy_han/hanargo/*.in
    begin
        cat $inFile
        # python main.py < $inFile
        ./a.out < $inFile
    end | ./bin/chk
end

exit

begin
        cat ./in/han0a.in
        python main.py < ./in/han0a.in
end | ./bin/chk