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
from datetime import datetime
from datetime import date
from openerp.addons.report_xls.report_xls import report_xls
from openerp.addons.report_xls.utils import rowcol_to_cell
from openerp.tools.translate import _
from openerp import api
from openerp.tools import DEFAULT_SERVER_DATE_FORMAT

class salesman_ca_categ_evolution_xls(report_xls):

    def _calc_quarter(self,c_specs, classe,valu_cell_style_center,salesman,quarter,ca_currency, date_from):
        date_from=datetime.strptime(date_from, DEFAULT_SERVER_DATE_FORMAT)
        if(ca_currency=='tnd'):
            self.cr.execute("select sum(cc_turnover) from report_salesman_turnover where product_classe_id =%s and salesman_id=%s and EXTRACT(QUARTER FROM date)=%s and EXTRACT(YEAR FROM date)=%s ",(classe.id,salesman.id,quarter, str(date_from.year)))
        else:
            self.cr.execute("select sum(turnover) from report_salesman_turnover where product_classe_id =%s and salesman_id=%s and EXTRACT(QUARTER FROM date)=%s and EXTRACT(YEAR FROM date)=%s ",(classe.id,salesman.id,quarter, str(date_from.year)))

        can= self.cr.fetchone()
        c_specs.append(('can'+str(quarter)+str(classe.id), 1, 20, 'number', can[0] or 0.0, None, valu_cell_style_center))
        self.cr.execute("select count(DISTINCT(partner_id)) from report_salesman_turnover where product_classe_id =%s and salesman_id=%s and EXTRACT(QUARTER FROM date)=%s and EXTRACT(YEAR FROM date)=%s ",(classe.id,salesman.id,quarter, str(date_from.year)))
        cbn= self.cr.fetchone()
        c_specs.append(('cbn'+str(quarter)+str(classe.id), 1, 20, 'text', str(cbn[0] or 0), None, valu_cell_style_center))

        if(ca_currency=='tnd'):
            self.cr.execute("select sum(cc_turnover) from report_salesman_turnover where product_classe_id =%s and salesman_id=%s and EXTRACT(QUARTER FROM date)=%s and EXTRACT(YEAR FROM date)=%s ",(classe.id,salesman.id,quarter, str(date_from.year - 1)))
        else:
            self.cr.execute("select sum(turnover) from report_salesman_turnover where product_classe_id =%s and salesman_id=%s and EXTRACT(QUARTER FROM date)=%s and EXTRACT(YEAR FROM date)=%s ",(classe.id,salesman.id,quarter, str(date_from.year - 1)))

        cann= self.cr.fetchone()
        c_specs.append(('cann'+str(quarter)+str(classe.id), 1, 20, 'number', cann[0] or 0.0, None, valu_cell_style_center))
        self.cr.execute("select count(DISTINCT(partner_id)) from report_salesman_turnover where product_classe_id =%s and salesman_id=%s and EXTRACT(QUARTER FROM date)=%s and EXTRACT(YEAR FROM date)=%s ",(classe.id,salesman.id,quarter, str(date_from.year-1)))
        cbnn= self.cr.fetchone()
        c_specs.append(('cbnn'+str(quarter)+str(classe.id), 1, 20, 'text', str(cbnn[0] or 0), None, valu_cell_style_center))

        return (c_specs,can,cann)

    def generate_xls_report(self, _p, _xs, data, objects, wb):
        datas= data['form'][0]
        env = api.Environment(self.cr, 1, {})
        if datas['salesman']:
            salesmans=env['res.partner'].browse([datas['salesman'][0]])
        else:
            salesmans=env['res.partner'].search([('salesman','=','TRUE')],order='id')

        classes=env['product.category'].search([('classe','=','TRUE'), ('name', 'not in', ['Services', 'All', 'Plastiques', 'Materiel Informatique', 'Immobilisation'])],order='id')

        for salesman in salesmans:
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
            if(datas['ca_currency']=='tnd'):
                c_specs = [  ('report_name', 4, 0, 'text', "CA Evolution en Dinars "),    ]
            else:
                c_specs = [  ('report_name', 4, 0, 'text', "CA Evolution en Euros "),    ]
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
            c_specs.append(('classe', 1, 40, 'text', _('Classe'), None, rh_cell_fill_style_left))
            #T1
            c_specs.append(('can1', 1, 20, 'text', _('CA T1 N'), None, rh_cell_style_center))
            c_specs.append(('caglobaln1', 1, 20, 'text', _('Nb client T1 N'), None, rh_cell_style_center))
            c_specs.append(('can11', 1, 20, 'text', _('CA T1 N-1'), None, rh_cell_style_center))
            c_specs.append(('caglobaln11', 1, 20, 'text', _('Nb client T1 N-1'), None, rh_cell_style_center))
            #T2
            c_specs.append(('can2', 1, 20, 'text', _('CA T2 N'), None, rh_cell_style_center))
            c_specs.append(('caglobaln2', 1, 20, 'text', _('Nb client T2 N'), None, rh_cell_style_center))
            c_specs.append(('can12', 1, 20, 'text', _('CA T2 N-1'), None, rh_cell_style_center))
            c_specs.append(('caglobaln12', 1, 20, 'text', _('Nb client T2 N-1'), None, rh_cell_style_center))
            #T3
            c_specs.append(('can3', 1, 20, 'text', _('CA T3 N'), None, rh_cell_style_center))
            c_specs.append(('caglobaln3', 1, 20, 'text', _('Nb client T3 N'), None, rh_cell_style_center))
            c_specs.append(('can13', 1, 20, 'text', _('CA T3 N-1'), None, rh_cell_style_center))
            c_specs.append(('caglobaln13', 1, 20, 'text', _('Nb client T3 N-1'), None, rh_cell_style_center))
            #T4
            c_specs.append(('can4', 1, 20, 'text', _('CA T4 N'), None, rh_cell_style_center))
            c_specs.append(('caglobaln4', 1, 20, 'text', _('Nb client T4 N'), None, rh_cell_style_center))
            c_specs.append(('can14', 1, 20, 'text', _('CA T4 N-1'), None, rh_cell_style_center))
            c_specs.append(('caglobaln14', 1, 20, 'text', _('Nb client T4 N-1'), None, rh_cell_style_center))

            #Cumul
            c_specs.append(('cant', 1, 20, 'text', _('CA Cumule N'), None, rh_cell_style_center))
            c_specs.append(('caglobalnt', 1, 20, 'text', _('Nb client Cumule N'), None, rh_cell_style_center))

            c_specs.append(('cant2', 1, 30, 'text', _('Objectif CA Cumule N'), None, rh_cell_style_center))
            c_specs.append(('caglobalnt2', 1, 30, 'text', _('Taux de Realisation Cumule N'), None, rh_cell_style_center))
            c_specs.append(('cant3', 1, 30, 'text', _('Potentiel du client annuel N'), None, rh_cell_style_center))
            c_specs.append(('caglobalnt3', 1, 30, 'text', _('Taux de penetration realise N'), None, rh_cell_style_center))

            c_specs.append(('can1t', 1, 20, 'text', _('CA Cumule N-1'), None, rh_cell_style_center))
            c_specs.append(('caglobaln1t', 1, 20, 'text', _('Nb client Cumule N-1'), None, rh_cell_style_center))
            c_specs.append(('caglobaln1tclasse', 1, 30, 'text', _('Nb client Portfeuille par classe'), None, rh_cell_style_center))
            c_specs.append(('caglobaln1tclasset1', 1, 30, 'text', _("Taux de client  n'ayant pas realise de CA N (%)"), None, rh_cell_style_center))
            c_specs.append(('caglobaln1tclasset2', 1, 30, 'text', _("Taux de client  n'ayant pas realise de CA N-1 (%)"), None, rh_cell_style_center))
            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rh_cell_style,set_column_size=True)
            ws.set_horz_split_pos(row_pos)

            #ligne
            for classe in classes:
                c_specs=[]
                c_specs.append((classe.id, 1, 40, 'text', classe.complete_name, None, rh_cell_style_left))

                #T1
                (c_specs,can1,cann1)=self._calc_quarter(c_specs,classe,valu_cell_style_center,salesman,1,datas['ca_currency'], datas['from_date'])
                #T2
                (c_specs,can2,cann2)=self._calc_quarter(c_specs,classe,valu_cell_style_center,salesman,2,datas['ca_currency'], datas['from_date'])
                #T3
                (c_specs,can3,cann3)=self._calc_quarter(c_specs,classe,valu_cell_style_center,salesman,3,datas['ca_currency'], datas['from_date'])
                #T4
                (c_specs,can4,cann4)=self._calc_quarter(c_specs,classe,valu_cell_style_center,salesman,4,datas['ca_currency'], datas['from_date'])

                #Total
                cantot=(can1[0] or 0.0) + (can2[0] or 0.0) + (can3[0] or 0.0) + (can4[0] or 0.0)
                self.cr.execute("select count(DISTINCT(partner_id)) from report_salesman_turnover where product_classe_id =%s and salesman_id=%s and EXTRACT(YEAR FROM date)=%s ",(classe.id,salesman.id, str(date.today().year)))
                cbntot= self.cr.fetchone()
                canntot=(cann1[0] or 0.0) + (cann2[0] or 0.0) + (cann3[0] or 0.0) + (cann4[0] or 0.0)
                self.cr.execute("select count(DISTINCT(partner_id)) from report_salesman_turnover where product_classe_id =%s and salesman_id=%s and EXTRACT(YEAR FROM date)=%s ",(classe.id,salesman.id, str(date.today().year-1)))
                cbnntot= self.cr.fetchone()
                c_specs.append(('cant'+str(classe.id), 1, 20, 'number', cantot, None, valu_cell_style_center))
                c_specs.append(('cbnt'+str(classe.id), 1, 20, 'text', str(cbntot[0] or 0), None, valu_cell_style_center))
                categ_ids = env['product.category'].search([('parent_id',
                                                                  'child_of', [classe.id])], order='id')
                self.cr.execute("select sum(salesman_goal_n), sum(partner_potentiel) from partner_categ_rel where categ_id = ANY (%s) and salesman_id = %s",
                    (categ_ids.ids, salesman.id))
                objn = self.cr.fetchone()
                objn1 = objn[0] or 0.0
                objn2 = objn[1] or 0.0
                raten = None
                raten2 = None
                if objn and cantot:
                    if objn[0] > 0 and cantot> 0:
                        if (datas['ca_currency'] == 'tnd'):
                            from_currency = salesman.company_id.currency_id
                            to_currency = salesman.company_id.sale_price_currency_id
                            objn1 = to_currency.compute_sale_conversion(objn[0], from_currency)
                        else:
                            objn1 = objn[0]
                        raten = (cantot / objn1) * 100
                    if objn[1] > 0 and cantot> 0:
                        if (datas['ca_currency'] == 'tnd'):
                            from_currency = salesman.company_id.currency_id
                            to_currency = salesman.company_id.sale_price_currency_id
                            objn2 = to_currency.compute_sale_conversion(objn[1], from_currency)
                        else:
                            objn2 = objn[1]
                        raten2 = (cantot / objn2) * 100

                c_specs.append(('obj' + str(classe.id), 1, 30, 'number', objn1, None, valu_cell_style_center))
                c_specs.append(('objn' + str(classe.id), 1, 30, 'number', raten, None, valu_cell_style_center))

                c_specs.append(('pot' + str(classe.id), 1, 30, 'number', objn2, None, valu_cell_style_center))
                c_specs.append(('potn' + str(classe.id), 1, 30, 'number', raten2, None, valu_cell_style_center))

                c_specs.append(('cannt'+str(classe.id), 1, 20, 'number', canntot, None, valu_cell_style_center))
                c_specs.append(('cbnnt'+str(classe.id), 1, 20, 'text', str(cbnntot[0] or 0), None, valu_cell_style_center))

                #nb client par classe en portfeulle
                categ_ids = env['product.category'].search([('parent_id', 'child_of', [classe.id])], order="id")
                salesman_partner_cls_rel_ids=self.pool.get('partner.categ.rel').search(self.cr,self.uid,[('salesman_id','=',salesman.id),('categ_id','in',categ_ids.ids)],order='id')
                salesman_partner_cls_ids=self.pool.get('partner.categ.rel').read(self.cr,self.uid,salesman_partner_cls_rel_ids,['partner_id'])
                partner_cls_ids=[]
                for salesman_cls_partner in salesman_partner_cls_ids:
                    partner_cls_ids.append(salesman_cls_partner['partner_id'][0])
                partner_cls_ids=set(partner_cls_ids)
                nbs_clss=len(partner_cls_ids)
                c_specs.append(('nb_client_prt_tot'+str(classe.id), 1, 30, 'text', str(nbs_clss), None, valu_cell_style_center))
                if nbs_clss>0:
                    taux_n=( (float(nbs_clss) - float(cbntot[0] or 0.0)) / float(nbs_clss) )*100
                    taux_n1=( (float(nbs_clss) - float(cbnntot[0] or 0.0)) / float(nbs_clss) )*100

                else:
                    taux_n=None
                    taux_n1=None
                c_specs.append(('taux_client_prt_tot_n'+str(classe.id), 1, 30, 'number', taux_n, None, valu_cell_style_center))
                c_specs.append(('taux_client_prt_tot_n1'+str(classe.id), 1, 30, 'number', taux_n1, None, valu_cell_style_center))

                row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
                row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=value_cell_style,set_column_size=True)
                ws.set_horz_split_pos(row_pos)

            absl_cnt = len(classes.ids)
            rt_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
            rt_cell_style_right = xlwt.easyxf(rt_cell_format + _xs['center'])
            rt_cell_style_decimal = xlwt.easyxf( rt_cell_format + _xs['center'], decimal_format)
            c_specs = [('empty', 1, 0, 'text', 'Total')]
            for i in range(20):
                j = i + 1
                amount_start = rowcol_to_cell(row_pos - absl_cnt, j)
                amount_stop = rowcol_to_cell(row_pos - 1, j)
                total_formula = 'SUM(%s:%s)' % (amount_start, amount_stop)
                if j % 2 !=0:
                    c_specs += [('total_%s' % j, 1, 0, 'number', None,   total_formula, rt_cell_style_decimal), ]
                else:
                    c_specs += [('total_%s' % j, 1, 0, 'text', None,   None, rt_cell_style_right), ]
            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rt_cell_style_right)

            #nb client en portfeulle
            salesman_partner_rel_ids=self.pool.get('partner.categ.rel').search(self.cr,self.uid,[('salesman_id','=',salesman.id)],order='id')
            salesman_partner_ids=self.pool.get('partner.categ.rel').read(self.cr,self.uid,salesman_partner_rel_ids,['partner_id'])
            partner_ids=[]
            for salesman_partner in salesman_partner_ids:
                partner_ids.append(salesman_partner['partner_id'][0])
            partner_ids=set(partner_ids)

            c_specs = [('empty', 1, 0, 'text', 'Nb client Portefeuille Total')]
            c_specs.append(('nb_client_tot', 1, 20, 'text', str(len(partner_ids)), None, rt_cell_style_decimal))
            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rt_cell_style_right)







salesman_ca_categ_evolution_xls('report.indicators.salesman_ca_categ_evolution_xls', 'salesman.ca.evolution')





