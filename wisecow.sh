#!/usr/bin/env bash

SRVPORT=4499
RSPFILE=response

rm -f $RSPFILE
mkfifo $RSPFILE

handleRequest() {
    local line cow
    while IFS= read -r line && [[ -n "${line%$'\r'}" ]]; do :; done
    cow=$(fortune | cowsay | sed 's/\&/\&amp;/g;s/</\&lt;/g;s/>/\&gt;/g')
    printf 'HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n<pre>%s</pre>\n' "$cow" > "$RSPFILE"
}

prerequisites() {
	command -v cowsay >/dev/null 2>&1 &&
	command -v fortune >/dev/null 2>&1 || 
		{ 
			echo "Install prerequisites."
			exit 1
		}
}

main() {
	prerequisites
	echo "Wisdom served on port=$SRVPORT..."

	while [ 1 ]; do
		cat $RSPFILE | nc -lN $SRVPORT | handleRequest
		sleep 0.01
	done
}

main
