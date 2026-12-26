FROM node:24-bookworm-slim
WORKDIR /app
# 对比图上的标题是中文，这个镜像本来一个字体都没有，不装会画成方块
RUN apt-get update && apt-get install -y --no-install-recommends fontconfig fonts-wqy-microhei && rm -rf /var/lib/apt/lists/*
# 运行时整个系统只读，字体缓存只能放 /tmp
ENV XDG_CACHE_HOME=/tmp
COPY scripts/model/package.json scripts/model/package-lock.json scripts/model/
RUN npm ci --prefix scripts/model --no-audit --no-fund
COPY scripts scripts
COPY src/shared/where.mjs src/shared/where.mjs
COPY server server
