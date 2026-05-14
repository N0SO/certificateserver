# certificate-server
Awards (certificates) server for MOQP certificates.

Serve up award certificate files from a template and a flat .tsv
(Tab Separated Variable) file. This is crude and dirty at
the moment, we wil clean it up an generalize in the 'off season'.

At initial commit it only serves category and state/province
certificates. SHOWME and MISSOURI to be added very soon.

## Requirements
1. Linux host (Raspberry Pi or cloud based VM will work).
2. Python3.
3. Pip3.
5. The specific  python modules listed in the file documents/requirements.txt.
6. High resolution .jpg or .png image of the certificate for a template.
7. A text file in Tab Separated Variable format (a .tsv file) that holds info to fill in on the template.
8. See the example .tsv files here for examples.

