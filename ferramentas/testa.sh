# teste do instalador em CÓPIA (teste_inst/jogo), nunca no jogo real
cd "$(dirname "$0")/.."
T=teste_inst/jogo; D="$(cygpath -w "$PWD/$T")"
A="2d.par string_tbl/string_tbl_en.stb update/string_tbl_patch_en.stb"
prep(){ rm -rf teste_inst; mkdir -p $T/string_tbl $T/update; printf MZ > $T/BinaryDomain.exe; for f in $A; do cp backup/$f $T/$f; done; }
est(){ r=""; for f in $A; do if cmp -s $T/$f backup/$f; then r="$r orig"; elif cmp -s $T/$f saida/$f; then r="$r PT"; else r="$r OUTRO"; fi; done; echo "$r | guardados: $(find $T/PTBR_Traducao/original -type f 2>/dev/null | wc -l)"; }
ins(){ MSYS_NO_PATHCONV=1 instalador/saida/teste.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART "/DIR=$D" "/LOG=$(cygpath -w $PWD/teste_inst/log_$2.txt)"; echo -n "$1 codigo $? ->"; est; }
des(){ MSYS_NO_PATHCONV=1 $T/PTBR_Traducao/unins000.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART; c=$?; sleep 8; echo -n "$1 codigo $c ->"; est; }
prep; echo -n "inicio ->"; est
ins instala 1; ins reinstala 2; des desinstala
powershell -NoProfile -Command "\$f=[IO.File]::Open('$D\\2d.par','Open','Read','None'); Start-Sleep 30; \$f.Close()" & sleep 3; ins "jogo aberto" 3; wait; echo -n "depois do jogo fechar ->"; est
printf x >> $T/string_tbl/string_tbl_en.stb; ins "versao diferente" 4; cp backup/string_tbl/string_tbl_en.stb $T/string_tbl/
ins "instala de novo" 5; cp backup/2d.par $T/; ins "Steam restaurou um arquivo" 6
printf x >> $T/2d.par; des "desinstala com o 2d.par atualizado pela Steam"; c1=$(cmp -s $T/2d.par backup/2d.par && echo igual || echo diferente); echo "  (2d.par atualizado ficou: $c1 ao original; esperado: diferente, nao mexe)"; cp backup/2d.par $T/
echo -n "final ->"; est; find $T -type f | grep -v "2d.par\|BinaryDomain.exe\|string_tbl\|update/"
