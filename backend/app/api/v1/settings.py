from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import logging

from app.database import get_db
from app.models.user_settings import UserSettings
from app.schemas.settings import SettingsResponse, SettingsUpdate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("", response_model=SettingsResponse)
def get_settings(
    db: Session = Depends(get_db)
):
    """
    获取用户设置
    
    返回当前用户的配置信息
    """
    try:
        # 获取默认用户(user_id=1)的设置
        settings = db.query(UserSettings).filter(UserSettings.user_id == 1).first()
        
        if not settings:
            # 如果不存在，创建默认设置
            settings = UserSettings(
                user_id=1,
                default_market="CN",
                weights={"fundamental": 0.4, "technical": 0.3, "sentiment": 0.3},
                refresh_interval=300,
                theme="light",
                favorite_symbols=[]
            )
            db.add(settings)
            db.commit()
            db.refresh(settings)
        
        return SettingsResponse.model_validate(settings)
        
    except Exception as e:
        logger.error(f"获取设置失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取设置失败: {str(e)}")


@router.put("", response_model=SettingsResponse)
def update_settings(
    update: SettingsUpdate,
    db: Session = Depends(get_db)
):
    """
    更新用户设置
    
    更新配置信息
    """
    try:
        # 获取设置
        settings = db.query(UserSettings).filter(UserSettings.user_id == 1).first()
        
        if not settings:
            raise HTTPException(status_code=404, detail="设置不存在")
        
        # 更新字段
        update_data = update.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            if value is not None:
                setattr(settings, field, value)
        
        db.commit()
        db.refresh(settings)
        
        return SettingsResponse.model_validate(settings)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新设置失败: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新设置失败: {str(e)}")
