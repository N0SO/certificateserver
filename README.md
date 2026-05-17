# certificate-server
Awards (certificates) server for MOQP certificates.

Serve up award certificate files from a template and a flat .tsv
(Tab Separated Variable) file. This is crude and dirty at
the moment, we wil clean it up and generalize in the 'off season'.
s
## Requirements
1. Linux host (Raspberry Pi or cloud based VM will work).
2. Python3.
3. Pip3.
5. The specific  python modules listed in the file documents / 
requirements.txt.
6. High resolution .jpg or .png image of the certificate with the
areas to be filled in by the server left blank for a template.
7. A text file in Tab Separated Variable format (a .tsv file) that 
holds info to fill in on the template. In our case, the files created
by the mqplabels program contains all the info we need, and then some.
8. See the example .tsv files here for examples. There is one for all
of the first/second place category and US State / Cananda Province
recipient, another for SHOWME recipients and a third for MISSOURI 
recipients.

