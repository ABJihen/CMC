# -*- coding: utf-8 -*-
import xmlrpclib
import ssl
import datetime
import time
from openerp import models, fields, api, _
from openerp.osv import expression,osv
from openerp.exceptions import Warning
import sys
from dateutil.relativedelta import relativedelta
from datetime import datetime, date
import logging
_logger = logging.getLogger(__name__)

class SendFailedMails(models.Model):
    _inherit = 'mail.mail'

    def send_failed_mail(self, cr, uid, ids=None, context=None):    
        now = datetime.now()
        default=now + relativedelta(months=-1, day=1)
        mail_failed_list = self.pool.get('mail.mail').search(cr,uid,[('state', '=', 'exception'), ('date', '>=', str(default))], limit=20)
        mail_failed = self.pool.get('mail.mail').browse(cr,uid,mail_failed_list)
        for failed_mail in mail_failed:
            failed_mail.write({'state' :'outgoing'})