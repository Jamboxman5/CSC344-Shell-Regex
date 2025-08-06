import os
import re
import tarfile
import subprocess
import csv

def getID(fileName):
    split = fileName.split("_")
    nameEnd = split[len(split) - 1]
    id = nameEnd.split(".")[0]
    return id

def getEmail(id):
    with open("Roster.csv", "r") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row['Student ID'] == id:
                return row['Email address']

def sendEmail(target, subject, text, attachment=None):
    try:
        mutt_command = ["mutt", "-s", subject, target]

        if attachment:
            mutt_command.extend(["-a", attachment, "--"])

        process = subprocess.run(
            mutt_command,
            input=text,
            text=True,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        print(f"Email sent successfully: {process.stdout}")
    except subprocess.CalledProcessError as e:
        print(f"Error sending email: {e.stderr}")


patternAddress = r'(?<!\d\d )(?<!\.)\b\d+\s(?:[A-Z][a-z]*\.?\s)+[A-Z][a-z]*\.?'

patternPhone1 = r"\d{3}-\d{3}-\d{4}\b"
patternPhone2 = r"\(\d{3}\)\s?\d{3}-\d{4}\b"

patternEmail = r'(?<!\S)[\w\.-]+@[A-Za-z0-9-]+\.(?:[A-Za-z0-9-]+\.)*[A-Za-z]{2,}(?!\S|-)'

patternDecimal = r"(?<![\d.,])(?<!\$)-\s*\d+\.\d+(?!\.\d)|(?<![\d.,])(?<!\$)\b\d+\.\d+(?!\.\d)"

patternPrice = r"\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?(?!\.\d)(?!\d,\d)(?!,\d)"

directory = "submissions"

ids = []

for fileName in os.listdir(directory):
    filePath = os.path.join(directory, fileName)
    if os.path.isfile(filePath):
        with open(filePath, "r") as file:
            contents = file.read()

            id = getID(fileName)
            ids.append(id)
            print(id)
            score = 0

            addresses = re.findall(patternAddress, contents)
            print(addresses)
            addressScore = min(len(addresses) * 4, 20)
            score += addressScore

            phones = re.findall(patternPhone1, contents) + re.findall(patternPhone2, contents)
            print(phones)
            phoneScore = min(len(phones) * 4, 20)
            score += phoneScore

            emails = re.findall(patternEmail, contents)
            print(emails)
            emailScore = min(len(emails) * 4, 20)
            score += emailScore

            decimals = re.findall(patternDecimal, contents)
            print(decimals)
            decimalScore = min(len(decimals) * 4, 20)
            score += decimalScore

            prices = re.findall(patternPrice, contents)
            print(prices)
            priceScore = min(len(prices) * 4, 20)
            score += priceScore

            print(score)


            html = ("<!DOCTYPE html>"
                    "<html>"
                    "<head>"
                    "<title>Student " + str(id) +
                    " Report</title>"
                    "</head>"
                    "<body>"
                    "<h1><a href=\"submissions\\submission_student_" + str(id) + ".txt\">submission_student_" + str(id) + "</a> Report"
                    " (" + str(score) + "/100)"
                    "</h1>"
                    "<p>" + "(" + str(addressScore) + "/20) " 
                    "Addresses:" +
                    str(addresses) +
                    " <br>"
                    "</p>"
                    "<br>"
                    "<p>" + "(" + str(phoneScore) + "/20) " 
                    "Phones:" +
                    str(phones) +
                    " <br>"
                    "</p>"
                    "<br>"
                    "<p>" + "(" + str(emailScore) + "/20) " 
                    "Emails:" +
                    str(emails) +
                    " <br>"
                    "</p>"
                    "</p>"
                    "<br>"
                    "<p>" + "(" + str(decimalScore) + "/20) " 
                    "Decimals:" +
                    str(decimals) +
                    " <br>"
                    "</p>"
                    "<br>"
                    "<p>" + "(" + str(priceScore) + "/20) " 
                    "Prices:" +
                    str(prices) +
                    " <br>"
                    "</p>"
                    "</body>"
                    "</html>")


            out = open("report_student_" + id + ".html", "w")
            out.write(html)
            out.close()

links = []

for id in ids:
    links += "<a href=\"report_student_" + id + ".html\">report_student_" + id + "</a><br>"

indexHtml = ("<!DOCTYPE html>"
            "<html>"
            "<head>"
            "<title>Student Reports</title>"
            "</head>"
            "<body>" 
            "<p>Reports:<br>")

for link in links:
    indexHtml += link

array1 = [1, 2 , 3]
array2 = [4, 5, 6]
array3 = array1 + array2 # [1, 2, 3, 4, 5, 6]

indexHtml += (" <br>"
            "</p>"
            "<br>"
            "</body>"
            "</html>")

out = open("index.html", "w")
out.write(indexHtml)
out.close()

with tarfile.open("SamThompson344Reports.tar.gz", "w:gz") as tar:
    for fileName in os.listdir():
        if fileName.__contains__(".html"): tar.add(fileName)
    for fileName in os.listdir("submissions"):
        tar.add("submissions/" + fileName)


for id in ids:
    sendEmail(str(getEmail(id)),
              str(id) + " Report",
              "",
              "report_student_" + str(id) + ".html")

profEmail = input("Professor's Email? ")

sendEmail(str(profEmail),
          "CSC344 Python Project Reports",
          "",
          "SamThompson344Reports.tar.gz")