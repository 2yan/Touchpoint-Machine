import smtplib
from string import Template
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import credentials_management as creds

def get_contacts(filename):
    names = []
    emails = []
    with open(filename, mode='r', encoding='utf-8') as contacts_file:
        for a_contact in contacts_file:
            names.append(a_contact.split()[0])
            emails.append(a_contact.split()[1])
    return names, emails

def read_template(filename):
    with open(filename, mode='r', encoding='utf-8') as template_file:
        template_file_content = template_file.read()
    return Template(template_file_content)


def send_mail(e):
    # Get reporting email credentials
    response = creds.get_key('email_server')
    # generate a new password
    creds.overwrite_password(response)
    
    # Setup SMTP object
    s = smtplib.SMTP('smtp.office365.com', 587)
    s.ehlo()
    s.starttls()
    s.login('reporting@yourcompany.com', response.json())

    # Get contacts & message template
    names, emails = get_contacts('contacts.txt')
    message_template = read_template('email_message.txt')

    # Send emails to each address with csv attached+
    for name, email in zip(names, emails):
        msg = MIMEMultipart()
        
        #Add person's name into message text
        message = message_template.substitute(e=e)
        
        msg['From'] = 'reporting@yourcompany.com'
        msg['To'] = email
        msg['Subject'] = 'Touchpoints Error'
        
        # Add message body text
        msg.attach(MIMEText(message, 'plain'))
                
        s.send_message(msg)
        del msg
        
    s.quit()
    print(e+'\n sent to ')
    print(', '.join(str(e) for e in emails))
