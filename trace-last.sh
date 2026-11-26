#Find and trace last trace
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/messages.sh"
unset -v latest
for dir in `find . -type d`
do
    file=${dir}/trace.txt
    [ -e ${file} ] && [[ $file -nt $latest ]] && latest=$file
done
cat ${latest}
minfo "Latest trace : $latest."

