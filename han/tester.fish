 for inFile in testy_han/in2/*.in
    begin
        cat $inFile
        python main.py < $inFile
    end | ./bin/chk
end