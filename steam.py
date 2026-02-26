import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pandas_profiling import ProfileReport

train = pd.read_csv('data/zhengqi_train.txt', sep='\t')
test = pd.read_csv('data/zhengqi_test.txt', sep='\t')

profile = ProfileReport(train, title="工业蒸汽量预测 - 数据探索报告", minimal=True)
profile.to_file("eda_report.html")

plt.figure(figsize=(10, 6))
sns.histplot(train['target'], kde=True)
plt.title('目标变量 (蒸汽量) 分布')
plt.show()

# 选取部分数值特征绘制分布图
num_cols = train.select_dtypes(include=[np.number]).columns[:10] # 仅展示前10个
plt.figure(figsize=(15, 10))
for i, col in enumerate(num_cols):
    plt.subplot(3, 4, i+1)
    sns.histplot(train[col], kde=True)
    plt.title(col)
plt.tight_layout()
plt.show()

# 相关性热图 (关注与 target 的相关性)
plt.figure(figsize=(12, 10))
# 计算与 target 相关性最高的前 15 个特征
corr_matrix = train.corr()
top_corr_features = corr_matrix['target'].abs().sort_values(ascending=False).head(15).index
sns.heatmap(train[top_corr_features].corr(), annot=True, cmap='coolwarm', fmt=".2f")
plt.title('核心特征相关性热图')
plt.show()



from sklearn.impute import SimpleImputer
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split

# 合并数据集以便统一处理 (标记训练集和测试集)
train['is_train'] = 1
test['is_train'] = 0
data = pd.concat([train, test], axis=0)

# 缺失值填充
num_cols = data.select_dtypes(include=[np.number]).columns.drop(['target', 'is_train'])
cat_cols = data.select_dtypes(include=['object']).columns

# 数值型填充均值
imputer_num = SimpleImputer(strategy='mean')
data[num_cols] = imputer_num.fit_transform(data[num_cols])

# 分类型填充众数 (如果有分类特征)
if len(cat_cols) > 0:
    imputer_cat = SimpleImputer(strategy='most_frequent')
    data[cat_cols] = imputer_cat.fit_transform(data[cat_cols])

    # 编码转换 (LabelEncoder 或 OneHot)
    # 本数据集多为数值型，若有分类变量需处理
    le = LabelEncoder()
    for col in cat_cols:
        data[col] = le.fit_transform(data[col].astype(str))

# 分离训练集和测试集
train_processed = data[data['is_train'] == 1].drop(['is_train'], axis=1)
test_processed = data[data['is_train'] == 0].drop(['is_train', 'target'], axis=1)

X = train_processed.drop('target', axis=1)
y = train_processed['target']

# 特征缩放 (StandardScaler)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
test_scaled = scaler.transform(test_processed)

X = pd.DataFrame(X_scaled, columns=X.columns)
test_processed = pd.DataFrame(test_scaled, columns=test_processed.columns)



from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from sklearn.model_selection import cross_val_score, KFold
from sklearn.metrics import make_scorer, mean_squared_error

# 定义评估函数 (RMSE)
def rmse_score(y_true, y_pred):
    return np.sqrt(mean_squared_error(y_true, y_pred))

scorer = make_scorer(rmse_score, greater_is_better=False)
kfold = KFold(n_splits=5, shuffle=True, random_state=42)

models = {
    'Linear Regression': LinearRegression(),
    'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
    'XGBoost': XGBRegressor(n_estimators=100, learning_rate=0.1, random_state=42)
}

results = {}

for name, model in models.items():
    scores = cross_val_score(model, X, y, cv=kfold, scoring=scorer)
    mean_rmse = -scores.mean()
    results[name] = mean_rmse
    print(f"{name}: {mean_rmse:.4f} (+/- {scores.std():.4f})")

# 通常 XGBoost 在此类表格数据中表现最好
best_model_name = min(results, key=results.get)
print(f"\n 最佳模型: {best_model_name}")



from sklearn.model_selection import GridSearchCV
from sklearn.feature_selection import SelectKBest, f_regression

# 特征选择
selector = SelectKBest(score_func=f_regression, k=20)
X_selected = selector.fit_transform(X, y)
feature_mask = selector.get_support()
selected_features = X.columns[feature_mask]
print(f"选中特征 ({len(selected_features)}): {list(selected_features)}")

# 更新测试集
test_selected = selector.transform(test_processed)

# 网格搜索调参
param_grid = {
    'n_estimators': [100, 200],
    'max_depth': [3, 5, 7],
    'learning_rate': [0.05, 0.1]
}

xgb = XGBRegressor(random_state=42)
grid_search = GridSearchCV(xgb, param_grid, cv=3, scoring=scorer, n_jobs=-1, verbose=1)

grid_search.fit(X_selected, y)

print(f"最佳参数: {grid_search.best_params_}")
print(f"最佳交叉验证 RMSE: {-grid_search.best_score_:.4f}")

best_model = grid_search.best_estimator_

