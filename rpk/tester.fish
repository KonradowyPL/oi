#!/bin/fish

#  for inFile in testy_han/in2/*.in
#     begin
#         cat $inFile
#         # python main.py < $inFile
#         ./a.out < $inFile
#     end | ./bin/chk
# end

# exit

begin
        cat /home/konradowy/Projects/rpk-paczka/tests/in/rpk0g.in
        cat /home/konradowy/Projects/rpk-paczka/tests/out/rpk0g.out
        python main.py < /home/konradowy/Projects/rpk-paczka/tests/in/rpk0g.in
end | /home/konradowy/Projects/rpk-paczka/chk

echo $status