#!/bin/bash
NAME=$1
tools cloud_browser_scheduler acquire --config config-c --save-cookies --task-description "AItools deploy PAT $NAME" --url https://github.com/settings/personal-access-tokens/new --json > /tmp/lease.json
L=$(jq -r .lease_id /tmp/lease.json); T=1; echo $L > /tmp/L
rd(){ tools cloud_browser read-page --lease-id $L --tab-id $T > /tmp/p.txt; }
ref(){ grep -E "$1" /tmp/p.txt | head -1 | grep -o 'ref=n[0-9]*' | cut -d= -f2; }
clk(){ tools cloud_browser click --lease-id $L --ref $1 >/dev/null; sleep 1; }
rd
tools cloud_browser form-input --lease-id $L --tab-id $T --ref $(ref 'textbox "Token name"') --value "$NAME" >/dev/null
clk $(ref 'button "30 days'); rd; clk $(ref 'menuitemradio "7 days'); rd
clk $(ref 'radio "Only select repositories"'); rd
clk $(ref 'button "Select repositories"'); sleep 1; rd
clk $(ref 'option "abhishekpushp07-debug/AItools no description'); 
tools cloud_browser key-press --lease-id $L --tab-id $T --key escape >/dev/null; rd
clk $(ref 'button "Add permissions"'); rd
clk $(ref 'option "Contents"'); clk $(ref 'option "Metadata"') ; tools cloud_browser key-press --lease-id $L --tab-id $T --key escape >/dev/null; rd
clk $(ref 'button "Access:Read-only"'); rd
clk $(ref 'menuitem "Read and write"'); rd
grep -E 'Access|Selected|Contents|Metadata' /tmp/p.txt | head -12
clk $(ref 'button "Generate token"'); rd
clk $(ref 'button "Generate token"'); sleep 4
: > /tmp/pat.txt
for i in 1 2 3; do
tools cloud_browser execute-js --lease-id $L --tab-id $T --json --script 'let o=[];for(const e of document.querySelectorAll("*")){for(const a of e.attributes){const m=a.value.match(/github_pat_[A-Za-z0-9_]+/);if(m)o.push(m[0])} if(e.value&&/github_pat_/.test(e.value))o.push(e.value)};return o[0]||""' > /tmp/r.json
jq -r '.result // .value // .' /tmp/r.json | grep -o 'github_pat_[A-Za-z0-9_]*' | head -1 | tr -d '\n' > /tmp/pat.txt; rm -f /tmp/r.json
[ -s /tmp/pat.txt ] && break; sleep 3; done
chmod 600 /tmp/pat.txt; wc -c /tmp/pat.txt
tools workspace put --path /tmp/pat.txt
