#!/usr/bin/env python3
# coding: utf-8
# File: MedicalGraph.py
# Author: lhy<lhy_in_blcu@126.com,https://huangyong.github.io>
# Date: 18-10-3

import os
import json
from py2neo import Graph, Node


class MedicalGraph:
    def __init__(self):
        cur_dir = '/'.join(os.path.abspath(__file__).split('/')[:-1])
        self.data_path = os.path.join(cur_dir, 'data/medical.json')

        # ✅ 使用 bolt 协议
        self.g = Graph("bolt://126.0.0.1:7687", auth=("neo4j", ""))

    '''读取文件'''
    def read_nodes(self):
        drugs, foods, checks = [], [], []
        departments, producers, diseases, symptoms = [], [], [], []
        disease_infos = []

        # 构建节点实体关系
        rels_department = []
        rels_noteat = []
        rels_doeat = []
        rels_recommandeat = []
        rels_commonddrug = []
        rels_recommanddrug = []
        rels_check = []
        rels_drug_producer = []
        rels_symptom = []
        rels_acompany = []
        rels_category = []

        count = 0
        for data in open(self.data_path, encoding="utf-8"):
            disease_dict = {}
            count += 1
            print("读取第", count, "条数据")
            data_json = json.loads(data)
            disease = data_json['name']
            disease_dict['name'] = disease
            diseases.append(disease)
            disease_dict.update({
                'desc': '',
                'prevent': '',
                'cause': '',
                'easy_get': '',
                'cure_department': '',
                'cure_way': '',
                'cure_lasttime': '',
                'symptom': '',
                'cured_prob': ''
            })

            # 症状关系
            if 'symptom' in data_json:
                symptoms += data_json['symptom']
                for symptom in data_json['symptom']:
                    rels_symptom.append([disease, symptom])

            # 并发症
            if 'acompany' in data_json:
                for acompany in data_json['acompany']:
                    rels_acompany.append([disease, acompany])

            # 其他疾病信息
            for key in ['desc', 'prevent', 'cause', 'get_prob', 'easy_get', 'cure_way', 'cure_lasttime', 'cured_prob']:
                if key in data_json:
                    disease_dict[key] = data_json[key]

            # 科室信息
            if 'cure_department' in data_json:
                cure_department = data_json['cure_department']
                if len(cure_department) == 1:
                    rels_category.append([disease, cure_department[0]])
                elif len(cure_department) == 2:
                    big, small = cure_department
                    rels_department.append([small, big])
                    rels_category.append([disease, small])
                disease_dict['cure_department'] = cure_department
                departments += cure_department

            # 药物
            if 'common_drug' in data_json:
                common_drug = data_json['common_drug']
                drugs += common_drug
                for drug in common_drug:
                    rels_commonddrug.append([disease, drug])
            if 'recommand_drug' in data_json:
                recommand_drug = data_json['recommand_drug']
                drugs += recommand_drug
                for drug in recommand_drug:
                    rels_recommanddrug.append([disease, drug])

            # 食物
            if 'not_eat' in data_json:
                not_eat = data_json['not_eat']
                for _not in not_eat:
                    rels_noteat.append([disease, _not])
                foods += not_eat
            if 'do_eat' in data_json:
                do_eat = data_json['do_eat']
                for _do in do_eat:
                    rels_doeat.append([disease, _do])
                foods += do_eat
            if 'recommand_eat' in data_json:
                recommand_eat = data_json['recommand_eat']
                for _recommand in recommand_eat:
                    rels_recommandeat.append([disease, _recommand])
                foods += recommand_eat

            # 检查
            if 'check' in data_json:
                check = data_json['check']
                for _check in check:
                    rels_check.append([disease, _check])
                checks += check

            # 药品生产商
            if 'drug_detail' in data_json:
                drug_detail = data_json['drug_detail']
                producers += [i.split('(')[0] for i in drug_detail]
                for i in drug_detail:
                    rels_drug_producer.append([i.split('(')[0], i.split('(')[-1].replace(')', '')])

            disease_infos.append(disease_dict)

        return (set(drugs), set(foods), set(checks), set(departments), set(producers), set(symptoms),
                set(diseases), disease_infos, rels_check, rels_recommandeat, rels_noteat, rels_doeat,
                rels_department, rels_commonddrug, rels_drug_producer, rels_recommanddrug, rels_symptom,
                rels_acompany, rels_category)

    '''建立节点'''
    def create_node(self, label, nodes):
        count = 0
        for node_name in nodes:
            node = Node(label, name=node_name)
            self.g.create(node)
            count += 1
            print(f"[节点创建] {label}: {count}/{len(nodes)}")
        return

    '''创建疾病节点'''
    def create_diseases_nodes(self, disease_infos):
        count = 0
        for disease_dict in disease_infos:
            node = Node("Disease", **disease_dict)
            self.g.create(node)
            count += 1
            print(f"[疾病节点创建] {count}/{len(disease_infos)}")
        return

    '''创建图谱节点'''
    def create_graphnodes(self):
        Drugs, Foods, Checks, Departments, Producers, Symptoms, Diseases, disease_infos, \
        *_ = self.read_nodes()

        self.create_diseases_nodes(disease_infos)
        self.create_node('Drug', Drugs)
        self.create_node('Food', Foods)
        self.create_node('Check', Checks)
        self.create_node('Department', Departments)
        self.create_node('Producer', Producers)
        self.create_node('Symptom', Symptoms)

    '''创建图谱边'''
    def create_graphrels(self):
        Drugs, Foods, Checks, Departments, Producers, Symptoms, Diseases, disease_infos, \
        rels_check, rels_recommandeat, rels_noteat, rels_doeat, rels_department, \
        rels_commonddrug, rels_drug_producer, rels_recommanddrug, rels_symptom, \
        rels_acompany, rels_category = self.read_nodes()

        relation_list = [
            ('Disease', 'Food', rels_recommandeat, 'recommand_eat', '推荐食谱'),
            ('Disease', 'Food', rels_noteat, 'no_eat', '忌吃'),
            ('Disease', 'Food', rels_doeat, 'do_eat', '宜吃'),
            ('Department', 'Department', rels_department, 'belongs_to', '属于'),
            ('Disease', 'Drug', rels_commonddrug, 'common_drug', '常用药品'),
            ('Producer', 'Drug', rels_drug_producer, 'drugs_of', '生产药品'),
            ('Disease', 'Drug', rels_recommanddrug, 'recommand_drug', '好评药品'),
            ('Disease', 'Check', rels_check, 'need_check', '诊断检查'),
            ('Disease', 'Symptom', rels_symptom, 'has_symptom', '症状'),
            ('Disease', 'Disease', rels_acompany, 'acompany_with', '并发症'),
            ('Disease', 'Department', rels_category, 'belongs_to', '所属科室')
        ]

        for start_node, end_node, edges, rel_type, rel_name in relation_list:
            print(f"[创建关系] {rel_type} 共 {len(edges)} 条")
            self.create_relationship(start_node, end_node, edges, rel_type, rel_name)

    '''安全创建关系'''
    def create_relationship(self, start_node, end_node, edges, rel_type, rel_name):
        count = 0
        set_edges = set(['###'.join(edge) for edge in edges])
        total = len(set_edges)

        for edge_str in set_edges:
            p, q = edge_str.split('###')
            query = f"""
            MATCH (p:{start_node}), (q:{end_node})
            WHERE p.name=$p_name AND q.name=$q_name
            CREATE (p)-[r:{rel_type} {{name:$rel_name}}]->(q)
            """
            try:
                self.g.run(query, p_name=p, q_name=q, rel_name=rel_name)
                count += 1
                if count % 10 == 0 or count == total:
                    print(f"{rel_type} 已创建 {count}/{total} 条")
            except Exception as e:
                print(f"[错误] 关系创建失败: {p} -> {q}, 类型: {rel_type}, 错误: {e}")


if __name__ == '__main__':
    handler = MedicalGraph()
    print("Step 1: 导入图谱节点中")
    handler.create_graphnodes()
    print("Step 2: 导入图谱边中")
    handler.create_graphrels()
    print("完成！可以打开 Neo4j Browser 查看节点和边")
