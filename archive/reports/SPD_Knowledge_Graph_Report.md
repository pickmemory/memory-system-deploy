# SPD 服务采购知识图谱报告

**生成时间**: 2026-02-03  
**Memory System API**: http://localhost:8000  
**会话ID**: spd_purchase_knowledge_graph

---

## 📊 知识图谱概览

**统计信息**:
- ✅ 总实体数: 18
- ✅ 成功存储: 18/18 (100%)
- ✅ 聚合根: 2
- ✅ 实体: 5
- ✅ 值对象: 4
- ✅ 业务概念: 7

---

## 🏗️ DDD 架构层次

### 1. 聚合根层 (Aggregate Root)

#### 1.1 ServicePurchaseProvisionalOrder (服务采购前置订单)
- **类型**: 聚合根
- **用途**: 订单草稿/购物车
- **状态**: 草稿状态
- **职责**: 
  - 管理订单明细（ServicePurchaseProvisionalOrderDetail）
  - 管理项目拆分（ServicePurchaseProvisionalOrderProject）
  - 关联应收应付单（Credit/Debt）
  - 转换为正式服务采购订单

**关系类型**:
- `HAS_AGGREGATE` → ServicePurchaseProvisionalOrderDetail
- `HAS_AGGREGATE` → ServicePurchaseProvisionalOrderProject
- `HAS_ASSOCIATION` → ServicePurchaseProvisionalOrderCredit
- `HAS_ASSOCIATION` → ServicePurchaseProvisionalOrderDebt
- `TRANSFORMS_TO` → ServicePurchase

#### 1.2 ServicePurchase (服务采购订单)
- **类型**: 聚合根
- **用途**: 正式采购执行
- **状态**: 正式订单
- **来源**: 由前置订单转换而来

**关系类型**:
- `HAS_AGGREGATE` → ServicePurchaseDetail
- `DERIVED_FROM` → ServicePurchaseProvisionalOrder
- `BELONGS_TO_CUSTOMER` → Customer
- `BELONGS_TO_COMPANY` → Company
- `SUPPLIED_BY` → Agent

---

### 2. 实体层 (Entity)

#### 2.1 前置订单子实体

| 实体 | 描述 | 关键属性 |
|------|------|----------|
| **ServicePurchaseProvisionalOrderDetail** | 前置订单明细 | 服务项、税率、成本、有效期、质保类型 |
| **ServicePurchaseProvisionalOrderProject** | 前置订单项目（按事业部拆分） | 开票金额、成本金额、SPD折扣、事业部 |
| **ServicePurchaseProvisionalOrderCredit** | 关联应收单 | 客户应收款项 |
| **ServicePurchaseProvisionalOrderDebt** | 关联应付单 | 向供应商应付款项 |

#### 2.2 服务采购订单子实体

| 实体 | 描述 | 关键属性 |
|------|------|----------|
| **ServicePurchaseDetail** | 服务采购订单明细 | 服务项、税率、成本、质保、数量 |

---

### 3. 值对象层 (Value Object)

| 值对象 | 描述 | 关联 |
|--------|------|------|
| **ServiceContract** | 服务合同 | 附加到 ServicePurchase |
| **Project** | 项目信息 | 关联到订单和项目 |
| **Agent** | 供应商信息 | 供应给采购订单 |
| **Consignee** | 收货公司 | 接收采购订单 |

> **DDD 原则**: 值对象是不可变的，通过属性值判断相等性，不依赖唯一标识

---

### 4. 业务概念层 (Business Concepts)

#### 4.1 业务流程

**OrderTransformationProcess** (订单转换流程)
```
前置订单(草稿) 
  → 提交审核 
  → 按项目拆分 
  → 生成服务采购订单(正式)
```

#### 4.2 状态枚举

**ProvisionalOrderStatus** (前置订单状态)
- `Draft` (草稿)
- `PendingAudit` (待审核)
- `Audited` (已审核)
- `Completed` (已完成)

#### 4.3 分类体系

**ServiceItemType** (服务项类型)
- 技术服务
- 维修服务
- 培训服务
- 其他服务类型

> 不同类型有不同的业务规则和验证逻辑

#### 4.4 业务规则

| 规则 | 应用对象 | 约束 |
|------|----------|------|
| **ServiceItemValidationRule** | ServicePurchaseDetail | 技术服务必须填写数量且数量>0 |
| **CostValidationRule** | ServicePurchaseDetail | 所有服务项必须填写成本 |

---

### 5. 架构模式层 (Architectural Patterns)

#### 5.1 DDD 架构
- **模式**: 领域驱动设计 (Domain-Driven Design)
- **核心原则**:
  - 聚合根模式确保数据一致性
  - 前置订单和服务采购订单各自是独立的聚合边界
  - 通过聚合根管理内部实体的一致性

#### 5.2 Clean Architecture + Hexagonal
- **模式**: Clean Architecture + Hexagonal Architecture
- **层次**:
  1. **Domain** (领域层) - 核心业务逻辑，无外部依赖
  2. **Application** (应用层) - 用例编排
  3. **Infrastructure** (基础设施层) - 技术实现
  4. **Interface** (接口层) - API 接口

- **端口与适配器**:
  - **Port** (端口): 定义在 Domain 层的接口
  - **Adapter** (适配器): 在 Infrastructure 层的具体实现

> **依赖规则**: 依赖只能指向内层，外层不能依赖内层

---

## 🔗 关系类型定义

| 关系类型 | 说明 | 示例 |
|----------|------|------|
| `HAS_AGGREGATE` | 聚合关系（强拥有） | 前置订单 → 明细 |
| `HAS_ASSOCIATION` | 关联关系（弱关联） | 前置订单 → 应收单 |
| `TRANSFORMS_TO` | 转换关系 | 前置订单 → 服务采购订单 |
| `BELONGS_TO` | 归属关系 | 明细 → 订单 |
| `DERIVED_FROM` | 派生关系 | 订单明细 → 前置订单明细 |
| `SUPPLIED_BY` | 供应关系 | 订单 → 供应商 |
| `ASSOCIATED_WITH` | 关联关系 | 应收单 ↔ 前置订单 |
| `GENERATES` | 生成关系 | 项目 → 服务采购订单 |

---

## 📐 领域模型关系图

```
ServicePurchaseProvisionalOrder (聚合根)
  │
  ├─ HAS_AGGREGATE → ServicePurchaseProvisionalOrderDetail[]
  │                    └─ HAS_SERVICE_ITEM → ServiceItem
  │                    └─ HAS_WARRANTY → WarrantyProvider
  │
  ├─ HAS_AGGREGATE → ServicePurchaseProvisionalOrderProject[]
  │                    ├─ BELONGS_TO_DEPT → BusinessDept
  │                    ├─ BELONGS_TO_PROJECT → Project
  │                    └─ GENERATES → ServicePurchase
  │
  ├─ HAS_ASSOCIATION → ServicePurchaseProvisionalOrderCredit[] (应收单)
  │                     └─ RECEIVABLE_FROM → Customer
  │
  ├─ HAS_ASSOCIATION → ServicePurchaseProvisionalOrderDebt[] (应付单)
  │                     └─ PAYABLE_TO → Agent
  │
  └─ TRANSFORMS_TO → ServicePurchase (聚合根)
                         │
                         ├─ HAS_AGGREGATE → ServicePurchaseDetail[]
                         ├─ BELONGS_TO_CUSTOMER → Customer
                         ├─ BELONGS_TO_COMPANY → Company
                         └─ SUPPLIED_BY → Agent
```

---

## 🎯 业务场景示例

### 场景 1: 创建前置订单
1. 创建 `ServicePurchaseProvisionalOrder` (状态: Draft)
2. 添加 `ServicePurchaseProvisionalOrderDetail` (明细)
3. 按事业部拆分为 `ServicePurchaseProvisionalOrderProject` (项目)
4. 关联 `ServicePurchaseProvisionalOrderCredit/Debt` (应收/应付)

### 场景 2: 转换为正式订单
1. 前置订单提交审核
2. 每个项目生成独立的 `ServicePurchase`
3. `ServicePurchaseDetail` 从前置订单明细转换而来
4. 关联 `ServiceContract`, `Project`, `Agent` 等值对象

### 场景 3: 业务验证
- 技术服务类必须填写数量且数量>0
- 所有服务项必须填写成本
- 不同服务类型有不同的验证规则

---

## 🔍 查询示例

使用 Memory System API 查询知识图谱:

```python
# 查询前置订单概念
requests.post("http://localhost:8000/retrieve", json={
    "query": "前置订单是什么",
    "limit": 5
})

# 查询聚合根
requests.post("http://localhost:8000/retrieve", json={
    "query": "聚合根",
    "limit": 5
})

# 查询业务规则
requests.post("http://localhost:8000/retrieve", json={
    "query": "验证规则",
    "limit": 5
})

# 查询 DDD 架构
requests.post("http://localhost:8000/retrieve", json={
    "query": "DDD 架构",
    "limit": 5
})
```

---

## 📚 代码映射

### 聚合根文件位置
- `src/Inno.CorePlatform.Purchase.Domain/AggregateRoot/ServicePurchaseProvisionalOrders/ServicePurchaseProvisionalOrder.cs`
- `src/Inno.CorePlatform.Purchase.Domain/AggregateRoot/ServicePurchases/ServicePurchase.cs`

### 实体文件位置
- `ServicePurchaseProvisionalOrderDetail.cs`
- `ServicePurchaseProvisionalOrderProject.cs`
- `ServicePurchaseProvisionalOrderCredit.cs`
- `ServicePurchaseProvisionalOrderDebt.cs`
- `ServicePurchaseDetail.cs`

### 领域服务
- `src/Inno.CorePlatform.Purchase.Domain/DomainServices/ServicePurchases/ServicePurchaseDomainService.cs`
- `src/Inno.CorePlatform.Purchase.Domain/DomainServices/ServicePurchaseProvisionalOrders/ServicePurchaseProvisionalOrderDomainService.cs`

---

## ✅ 知识图谱验证

**验证结果**: ✅ 通过

**测试查询**:
1. ✅ "前置订单是什么" - 找到 3 条相关记忆
2. ✅ "服务采购订单" - 找到 3 条相关记忆
3. ✅ "聚合根" - 找到 3 条相关记忆
4. ✅ "DDD 架构" - 找到 3 条相关记忆
5. ✅ "验证规则" - 找到 3 条相关记忆
6. ✅ "订单转换" - 找到 3 条相关记忆

**语义检索质量**: 良好 (相似度分数 0.4-0.7)

---

## 🎉 总结

本知识图谱成功构建了 **SPD 服务采购模块** 的完整领域模型，包括:

1. **2 个聚合根**: 前置订单 + 服务采购订单
2. **5 个实体**: 明细、项目、应收、应付等
3. **4 个值对象**: 合同、项目、供应商、收货公司
4. **7 个业务概念**: 流程、状态、规则、架构模式

**用途**:
- ✅ 开发人员理解业务模型和技术架构
- ✅ 业务人员理解业务流程和规则
- ✅ AI 辅助分析和推理
- ✅ 代码生成和文档自动化

**下一步**:
- 可以继续扩展到其他采购模块（商品采购、库存采购等）
- 可以添加更多业务规则和验证逻辑
- 可以集成到开发文档系统

---

**生成工具**: Memory System API v1.0  
**知识图谱存储**: Neo4j + Qdrant  
**会话ID**: `spd_purchase_knowledge_graph`
