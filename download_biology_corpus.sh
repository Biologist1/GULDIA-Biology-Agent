#!/usr/bin/env bash

DEST="data/corpus/pdfs"

mkdir -p "$DEST"

download() {

    local name="$1"
    local url="$2"
    local target="$DEST/$name.pdf"

    if [ -s "$target" ] &&
       [ "$(head -c 5 "$target")" = "%PDF-" ]; then

        echo "ALREADY EXISTS: $name"
        return
    fi

    echo "DOWNLOADING: $name"

    if curl -fL \
        --retry 2 \
        --connect-timeout 30 \
        --max-time 1800 \
        "$url" \
        -o "$target.part" &&
       [ "$(head -c 5 "$target.part")" = "%PDF-" ]; then

        mv "$target.part" "$target"

        echo "SUCCESS: $name"

    else

        rm -f "$target.part"

        echo "FAILED: $name"
    fi
}

download "openstax_biology_2e" \
"https://d3bxy9euw4e147.cloudfront.net/oscms-prodcms/media/documents/Biology2e-OP_aHSFm3Y.pdf"

download "openstax_anatomy_physiology_2e" \
"https://assets.openstax.org/oscms-prodcms/media/documents/Anatomy_and_Physiology_2e_-_WEB_c9nD9QL.pdf"

download "openstax_microbiology" \
"https://assets.openstax.org/oscms-prodcms/media/documents/Microbiology-WEB.pdf"

download "biochemistry_free_for_all" \
"https://biochem.oregonstate.edu/sites/biochem.oregonstate.edu/files/2022-04/Biochemistry%20Free%20For%20All%201.3_compressed.pdf"

download "introduction_to_genetics" \
"https://opengenetics.pressbooks.tru.ca/open/download?type=pdf"

download "environmental_biology" \
"https://openoregon.pressbooks.pub/envirobiology/open/download?type=pdf"

download "meb_biyoloji_9" \
"https://ogmmateryal.eba.gov.tr/panel/upload/pdf/w40rb2rvrq0.pdf"

echo ""
echo "===== GULDIA SCIENTIFIC CORPUS ====="

ls -lh "$DEST"

echo ""
echo "===== TOTAL CORPUS SIZE ====="

du -sh "$DEST"
