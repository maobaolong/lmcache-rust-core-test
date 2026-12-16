# Run from the original build root, using an independent copy of the candidate.
source env.sh
mkdir -p tuned
cp -a new tuned/
(cd tuned/new && git apply ../../handoff.patch)
for item in one.sh next.sh old old.ready new.ready backend7 candidate src;do ln -s "../$item" "tuned/$item";done
awk '$1 == 3' plan.tsv > tuned/plan.tsv
cd tuned
sed 's|^base="$p"$|base="$(dirname "$p")"|' ../env.sh > env.sh
mkdir -p tmp evidence
run() {
    while read -r phase numa run lane suite;do
        [[ $numa == "$1" ]] || continue
        bash "$2" "$lane" "$run" "$suite" </dev/null
    done < plan.tsv
    echo "$1 COMPLETE"
}
run 1 next.sh & aux=$!
if [[ -n "${WAIT_FOR_PRIMARY:-}" ]]; then
    until grep -q '^0 COMPLETE' ../progress.log;do sleep 3;done
fi
run 0 one.sh
wait "$aux"
