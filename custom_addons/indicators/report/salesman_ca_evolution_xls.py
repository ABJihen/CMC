# -*- encoding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#
#    Copyright (c) 2013-2015 Noviat nv/sa (www.noviat.com).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program. If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

try:
    import xlwt
except:
    xlwt = None
import datetime

import time
from datetime import date
from openerp.addons.report_xls.report_xls import report_xls
from openerp.addons.report_xls.utils import rowcol_to_cell
from openerp.tools.translate import _
from openerp import api
import xmlrpclib
import ssl
import base64
from openerp.tools import DEFAULT_SERVER_DATE_FORMAT
from collections import defaultdict
from openerp.osv import osv
from collections import OrderedDict






class salesman_ca_evolution_xls(report_xls):

    def _get_overdue_partners_ids(self, company_id, partner_ids,
                              account_select,report_date=None, date_debut=None):

        """
        Select AR/AP moves and remove partially reconciled
        receivables/payables since these are on the report
        via the 'Amount Paid'.

        The following logic is used for this removal;
        Receivables: keep only Credit moves
        Payables: keep only Debit moves
        """
        env = api.Environment(self.cr, 1, {})

        def remove_filter(line):
            if line['reconcile_partial_id']:
                if line['type'] == 'receivable' and line['credit']:
                    return True
                elif line['type'] == 'payable' and line['debit']:
                    return True
            return False
        partners = set(
            [x.commercial_partner_id for x in env['res.partner'].browse(partner_ids)])

        overdue_partners = env['res.partner']
        open_moves = {}

        for partner in partners:

            self.cr.execute(
                "SELECT l.id, a.type, "
                "l.debit, l.credit, l.reconcile_partial_id, "
                "(CASE WHEN l.date_maturity IS NOT NULL THEN l.date_maturity "
                "ELSE ai.date_due END) AS date_maturity "
                "FROM account_move_line l "
                "INNER JOIN account_account a ON l.account_id = a.id "
                "INNER JOIN account_move am ON l.move_id = am.id "
                "LEFT OUTER JOIN account_invoice ai ON ai.move_id = am.id "
                "LEFT OUTER JOIN res_partner p ON l.partner_id = p.id "
                "WHERE l.partner_id = %s "
                "AND a.type IN ('receivable', 'payable') "
                "AND l.state != 'draft' AND l.reconcile_id IS NULL "
                "AND l.company_id = %s AND p.customer = TRUE "
                "AND (l.debit + l.credit) != 0 "
                "ORDER BY date_maturity",
                (partner.id, company_id)
            )
            all_lines = self.cr.dictfetchall()
            removes = filter(remove_filter, all_lines)
            remove_ids = [x['id'] for x in removes]
            lines = filter(lambda x: x['id'] not in remove_ids, all_lines)

            receivables = payables = []
            if account_select == 'receivable':
                receivables = filter(
                    lambda x: x['type'] == 'receivable', lines)
            if account_select == 'all':
                receivables = filter(
                    lambda x: x['type'] == 'receivable', lines)
                payables = filter(
                    lambda x: x['type'] == 'payable', lines)
                # remove payables which have been partially
                # reconciled with receivables
                ar_rec_partial_ids = [
                    x['reconcile_partial_id'] for x in filter(
                        lambda x: x['reconcile_partial_id'], receivables)]
                payables = filter(
                    lambda x: x['reconcile_partial_id'] not in
                    ar_rec_partial_ids, payables)

            #remove the partners with no entries beyond the maturity date
            if date_debut and report_date:
                receivables = filter(
                    lambda x: x['date_maturity'] and x['date_maturity'] >= report_date
                              and x['date_maturity'] < date_debut,
                    receivables)

            elif not date_debut and report_date:
                receivables = filter(
                    lambda x: x['date_maturity']
                              and x['date_maturity'] > report_date,
                    receivables)
            elif not report_date  and date_debut:
                receivables = filter(
                    lambda x: x['date_maturity']
                              and x['date_maturity'] < date_debut,
                    receivables)


            ar_ids = [x['id'] for x in receivables]
            if ar_ids:
                open_moves[str(partner.id)] = {
                    'ar_ids': ar_ids,
                }
                overdue_partners += partner

        return overdue_partners, open_moves


    def calc_total_due(self,partner,fin,debut):
        # calc echus
        tot_due = 0.0
        env = api.Environment(self.cr, 1, {})
        date_debut=None
        date_due=None
        if fin:
            date_due = datetime.date.today() - datetime.timedelta(fin)
            date_due = date_due.strftime('%Y-%m-%d')
        if debut:
            date_debut = datetime.date.today() - datetime.timedelta(debut)
            date_debut = date_debut.strftime('%Y-%m-%d')
        (p, open_moves) = self._get_overdue_partners_ids(partner.company_id.id, [partner.id], 'receivable', date_due,
                                                    date_debut)
        if open_moves:
            for entry in (env['account.move.line'].browse(open_moves[str(partner.id)]['ar_ids'])):
                sign = entry.credit and -1 or 1
                amount_residual = sign * entry.amount_residual
                tot_due = tot_due + amount_residual

        return tot_due


    def generate_xls_report(self, _p, _xs, data, objects, wb):
        datas= data['form'][0]
        env = api.Environment(self.cr, 1, {})
        if datas['salesman']:
            salesmans=env['res.partner'].browse([datas['salesman'][0]])
        else:
            salesmans=env['res.partner'].search([('salesman','=','TRUE')],order='id')


        # target_servers = env['purchase.synchronization.target.server'].search_read([('name','=','CRM')])
        # host_target = target_servers[0]['host']
        # port_target = int(target_servers[0]['port'])
        # db_target = target_servers[0]['db_name']
        # username_target = target_servers[0]['user']
        # password_target = target_servers[0]['password']
        # try:
        #     if(port_target):
        #         url1_target = '%s:%d/xmlrpc/2/common'%(host_target,port_target)
        #         url2_target = '%s:%d/xmlrpc/2/object'%(host_target,port_target)
        #     else:
        #         url1_target = '%s/xmlrpc/2/common'%(host_target)
        #         url2_target = '%s/xmlrpc/2/object'%(host_target)
        #     if('https' in host_target):
        #         ssl.PROTOCOL_SSLv23 = ssl.PROTOCOL_TLSv1
        #         common_target = xmlrpclib.ServerProxy(url1_target, verbose=False, use_datetime=False, context=ssl._create_unverified_context())
        #         uid_target = common_target.authenticate(db_target, username_target, password_target, {})
        #         target_connection = xmlrpclib.ServerProxy(url2_target, verbose=False, use_datetime=False, context=ssl._create_unverified_context())
        #     else:
        #         common_target = xmlrpclib.ServerProxy(url1_target, verbose=False, use_datetime=False)
        #         uid_target = common_target.authenticate(db_target, username_target, password_target, {})
        #         target_connection = xmlrpclib.ServerProxy(url2_target, verbose=False, use_datetime=False)
        #
        # except Exception, e:
        #     raise Warning( _("Unable to Connect to Database. 'Error: %s'") % e)

        for salesman in salesmans:
            #crm_salesman = target_connection.execute_kw(db_target, uid_target, password_target, 'res.partner', 'search_read', [[['email', '=', salesman.email]]], {'fields': ['user_ids','section_id','email'], 'limit': 1})

            report_name = salesman.name
            ws = wb.add_sheet(report_name[:31])
            ws.panes_frozen = True
            ws.remove_splits = True
            ws.portrait = 0  # Landscape
            ws.fit_width_to_pages = 1
            row_pos = 1

            # set print header/footer
            ws.header_str = self.xls_headers['standard']
            ws.footer_str = self.xls_footers['standard']

            # Title
            cell_style = xlwt.easyxf('font: bold true, height 200;' + _xs['bottom']+ _xs['fill_blue'])
            if(datas['ca_currency']=='tnd' ):
                c_specs = [  ('report_name', 4, 0, 'text', "CA Evolution en Dinars"),    ]
            else:
                c_specs = [  ('report_name', 4, 0, 'text', "CA Evolution en Euros"),]
            row_data = self.xls_row_template(c_specs, ['report_name'])
            row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=cell_style)
            row_pos += 1

            # Column headers
            rh_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
            rh_cell_style = xlwt.easyxf(rh_cell_format)
            rh_cell_style_center = xlwt.easyxf(rh_cell_format + _xs['center'])
            rh_cell_fill_style_left = xlwt.easyxf(rh_cell_format + _xs['left'])
            valu_cell_format = _xs['borders_all']
            value_cell_style = xlwt.easyxf(valu_cell_format)
            decimal_format = '0.000'
            valu_cell_style_center = xlwt.easyxf(valu_cell_format + _xs['center'],num_format_str=decimal_format)
            lf_cell_format = _xs['bold'] + _xs['borders_all']
            rh_cell_style_left = xlwt.easyxf(lf_cell_format + _xs['left'])

            #list column
            c_specs=[]
            c_specs.append(('client', 1, 40, 'text', _('Client'), None, rh_cell_fill_style_left))
            c_specs.append(('can', 1, 20, 'text', _('CA N'), None, rh_cell_style_center))
            c_specs.append(('caglobaln', 1, 20, 'text', _('CA Global N'), None, rh_cell_style_center))
            c_specs.append(('objn', 1, 20, 'text', _('Objectif CA Cumule N'), None, rh_cell_style_center))
            c_specs.append(('raten', 1, 20, 'text', _('Taux de Realisation Cumule N'), None, rh_cell_style_center))
            c_specs.append(('can1', 1, 20, 'text', _('CA N-1'), None, rh_cell_style_center))
            c_specs.append(('caglobaln1', 1, 20, 'text', _('CA Global N-1'), None, rh_cell_style_center))
            c_specs.append(('solde_client', 1, 20, 'text', _('Solde client'), None, rh_cell_style_center))
            c_specs.append(('total_impaid', 1, 20, 'text', _('Total impayés'), None, rh_cell_style_center))
            c_specs.append(('echus90', 1, 20, 'text', _('Echus <= 90j'), None, rh_cell_style_center))
            c_specs.append(('echus180', 1, 20, 'text', _('90j < Echus <= 180j'), None, rh_cell_style_center))
            c_specs.append(('echus360', 1, 20, 'text', _('180j < Echus <=360j'), None, rh_cell_style_center))
            c_specs.append(('echus500', 1, 20, 'text', _('Echus > 360j'), None, rh_cell_style_center))
            c_specs.append(('assurance', 1, 20, 'text', _('Assurance'), None, rh_cell_style_center))
            c_specs.append(('piste_number', 1, 20, 'text', _('Nombre piste'), None, rh_cell_style_center))
            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rh_cell_style,set_column_size=True)
            ws.set_horz_split_pos(row_pos)

            #liste des ligne
            salesman_partner_rel_ids=self.pool.get('partner.categ.rel').search(self.cr,self.uid,[('salesman_id','=',salesman.id)],order='id')
            salesman_partner_ids=self.pool.get('partner.categ.rel').read(self.cr,self.uid,salesman_partner_rel_ids,['partner_id'])
            partner_ids=[]
            for salesman_partner in salesman_partner_ids:
                partner_ids.append(salesman_partner['partner_id'][0])
            partner_ids=set(partner_ids)
            nb_can=0
            for partner in self.pool.get('res.partner').browse(self.cr,self.uid,partner_ids):
                # crm_piste=0
                # crm_partners = target_connection.execute_kw(db_target, uid_target, password_target, 'res.partner', 'search_read', [[['customs_code', '=', partner.customs_code]]], {'fields': ['property_product_pricelist_purchase','company_id'], 'limit': 1})
                # if crm_salesman and crm_partners:
                #     crm_piste = target_connection.execute_kw(db_target, uid_target, password_target, 'crm.lead', 'search_count', [[['user_id', '=', crm_salesman[0]['user_ids'][0]],['partner_id','=',crm_partners[0]['id']],['date_open','>=',time.strftime('%Y-01-01')],['date_open','<=',time.strftime('%Y-12-31')]]])

                partner_name=partner.name
                c_specs=[]
                date_from=datetime.datetime.strptime(datas['from_date'], DEFAULT_SERVER_DATE_FORMAT)
                c_specs.append((partner.id, 1, 40, 'text', partner_name, None, rh_cell_style_left))
                if(datas['ca_currency']=='tnd'):
                    self.cr.execute("select sum(cc_turnover) from report_salesman_turnover where partner_id =%s and salesman_id=%s and date >= %s and date <= %s ",(partner.id,salesman.id,(str((date_from.year))+'-01-01'),(str((date_from.year))+'-12-31')))
                    can= self.cr.fetchone()
                    self.cr.execute("select sum(cc_turnover) from report_salesman_turnover where partner_id =%s and salesman_id=%s and date >= %s and date <= %s ",(partner.id,salesman.id,(str((date_from.year)-1)+'-01-01'),(str((date_from.year)-1)+'-12-31')))
                    can1= self.cr.fetchone()
                    self.cr.execute("select sum(cc_turnover) from report_month_turnover where  partner_id = %s and date >= %s and date <= %s ",(partner.id,(str((date_from.year))+'-01-01'),(str((date_from.year))+'-12-31')))
                    caglobaln= self.cr.fetchone()
                    self.cr.execute("select sum(cc_turnover) from report_month_turnover where partner_id = %s and date >= %s and date <= %s ",(partner.id,(str((date_from.year)-1)+'-01-01'),(str((date_from.year)-1)+'-12-31')))
                    caglobaln1= self.cr.fetchone()
                else:
                    self.cr.execute("select sum(turnover) from report_salesman_turnover where partner_id =%s and salesman_id=%s and date >= %s and date <= %s ",(partner.id,salesman.id,(str((date_from.year))+'-01-01'),(str((date_from.year))+'-12-31')))
                    can= self.cr.fetchone()
                    self.cr.execute("select sum(turnover) from report_salesman_turnover where partner_id =%s and salesman_id=%s and date >= %s and date <= %s ",(partner.id,salesman.id,(str((date_from.year)-1)+'-01-01'),(str((date_from.year)-1)+'-12-31')))
                    can1= self.cr.fetchone()
                    self.cr.execute("select sum(turnover) from report_month_turnover where  partner_id = %s and date >= %s and date <= %s ",(partner.id,(str((date_from.year))+'-01-01'),(str((date_from.year))+'-12-31')))
                    caglobaln= self.cr.fetchone()
                    self.cr.execute("select sum(turnover) from report_month_turnover where partner_id = %s and date >= %s and date <= %s ",(partner.id,(str((date_from.year)-1)+'-01-01'),(str((date_from.year)-1)+'-12-31')))
                    caglobaln1= self.cr.fetchone()
                datas['date_account']=date.today()
                cann=can[0] or 0.0
                if cann>0:
                    nb_can=nb_can+ 1
                c_specs.append(('can'+str(partner.id), 1, 20, 'number', can[0] or 0.0, None, valu_cell_style_center))
                c_specs.append(('caglobaln'+str(partner.id), 1, 20, 'number', caglobaln[0] or 0.0, None, valu_cell_style_center))
                self.cr.execute(
                    "select sum(salesman_goal_n) from partner_categ_rel where partner_id = %s and salesman_id = %s",
                    (partner.id, salesman.id))
                objn = self.cr.fetchone()
                objn1= objn[0] or 0.0
                raten=None
                if objn and can:
                    if objn[0] > 0 and can[0]>0:
                        if(datas['ca_currency'] == 'tnd'):
                            from_currency= partner.company_id.currency_id
                            to_currency= partner.company_id.sale_price_currency_id
                            objn1 = to_currency.compute_sale_conversion(objn[0], from_currency)
                        else:
                            objn1=objn[0]
                        raten=(can[0] / objn1) * 100

                c_specs.append(('objn'+str(partner.id), 1, 20, 'number', objn1 or 0.0, None, valu_cell_style_center))
                c_specs.append(('raten'+str(partner.id), 1, 20, 'number', raten or 0.0, None, valu_cell_style_center))

                c_specs.append(('can1'+str(partner.id), 1, 20, 'number', can1[0] or 0.0, None, valu_cell_style_center))
                c_specs.append(('caglobaln1'+str(partner.id), 1, 20, 'number', caglobaln1[0] or 0.0, None, valu_cell_style_center))

                c_specs.append(('solde_client'+str(partner.id), 1, 20, 'number', partner._get_compte_customer(datas), None, valu_cell_style_center))
                impaid=partner._get_compte_cheque_impayed(datas) + partner._get_compte_traite_impayed(datas)
                c_specs.append(('total_inpaid'+str(partner.id), 1, 20, 'number', impaid, None, valu_cell_style_center))

                tot_due90=self.calc_total_due(partner, 90, 1)
                tot_due180 = self.calc_total_due(partner, 180, 90)
                tot_due360 = self.calc_total_due(partner, 360, 180)
                tot_due500=self.calc_total_due(partner, None, 360)

                c_specs.append(('echus90'+str(partner.id), 1, 20, 'number',tot_due90, None, valu_cell_style_center))
                c_specs.append(('echus180'+str(partner.id), 1, 20, 'number',tot_due180, None, valu_cell_style_center))
                c_specs.append(('echus360' + str(partner.id), 1, 20, 'number', tot_due360, None, valu_cell_style_center))
                c_specs.append(('echus500' + str(partner.id), 1, 20, 'number', tot_due500, None, valu_cell_style_center))
                c_specs.append(('assurance'+str(partner.id), 1, 20, 'number',partner.insurance_credit_limit, None, valu_cell_style_center))




                #c_specs.append(('piste_number'+str(partner.id), 1, 20, 'number', (crm_piste), None, valu_cell_style_center))

                row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
                row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=value_cell_style,set_column_size=True)
                ws.set_horz_split_pos(row_pos)


            #Total
            rt_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
            rt_cell_style_right = xlwt.easyxf(rt_cell_format + _xs['center'])
            rt_cell_style_decimal = xlwt.easyxf( rt_cell_format + _xs['center'], decimal_format)
            absl_cnt = len(partner_ids)

            c_specs = [('empty', 1, 0, 'text', 'Total')]
            for i in range(14):
                j = i + 1
                amount_start = rowcol_to_cell(row_pos - absl_cnt, j)
                amount_stop = rowcol_to_cell(row_pos - 1, j)
                total_formula = 'SUM(%s:%s)' % (amount_start, amount_stop)
                j+=1
                c_specs += [('total_%s' % j, 1, 0, 'number', None,   total_formula, rt_cell_style_decimal), ]
            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rt_cell_style_right)

            c_specs = [('empty', 1, 0, 'text', 'Nb client Total')]
            c_specs.append(('nb_client_tot', 1, 20, 'text', str(len(partner_ids)), None, valu_cell_style_center))
            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rt_cell_style_right)

            c_specs = [('empty', 1, 0, 'text', 'Nb client Total CA N')]
            c_specs.append(('nb_client_n_tot', 1, 20, 'text', str(nb_can), None, valu_cell_style_center))
            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rt_cell_style_right)

            c_specs = [('empty', 1, 0, 'text', 'Taux client sans CA annee N (%)')]
            if len(partner_ids)>0:
                taux=( (float(len(partner_ids)) - float(nb_can)) / float(len(partner_ids)) )*100
            else:
                taux= None
            c_specs.append(('nb_client_taux', 1, 20, 'number', taux, None, valu_cell_style_center))
            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rt_cell_style_right)

            c_specs = [('empty', 1, 0, 'text', 'Nb piste Total dans CRM')]
            # crm_piste_t=0
            # if crm_salesman:
            #     crm_piste_t = target_connection.execute_kw(db_target, uid_target, password_target, 'crm.lead', 'search_count', [[['user_id', '=', crm_salesman[0]['user_ids'][0]],['date_open','>=',time.strftime('%Y-01-01')],['date_open','<=',time.strftime('%Y-12-31')]]])

            #c_specs.append(('nb_pist_n_tot', 1, 20, 'text', str(crm_piste_t), None, valu_cell_style_center))
            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rt_cell_style_right)

salesman_ca_evolution_xls('report.indicators.salesman_ca_evolution_xls', 'salesman.ca.evolution')





