from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.enums import PaperStatus
from app.models.paper import Paper
from app.models.topic import PaperTopic, Topic


class TopicRepository:
    def __init__(self, db: Session):
        self.db = db

    def add_paper_topics(self, paper: Paper, names: dict[str, str]) -> None:
        # Lock the paper while linking tags so concurrent retries cannot duplicate links.
        self.db.query(Paper.id).filter(Paper.id == paper.id).with_for_update().one()
        existing_ids = {
            topic_id
            for (topic_id,) in self.db.query(PaperTopic.topic_id).filter_by(paper_id=paper.id)
        }
        # Use the same topic order across papers to avoid conflicting write order.
        for normalized_name, name in sorted(names.items()):
            topic = self.db.query(Topic).filter_by(normalized_name=normalized_name).first()
            if topic is None:
                try:
                    with self.db.begin_nested():
                        topic = Topic(name=name, normalized_name=normalized_name)
                        self.db.add(topic)
                        self.db.flush()
                except IntegrityError:
                    topic = self.db.query(Topic).filter_by(normalized_name=normalized_name).one()
            if topic.id not in existing_ids:
                self.db.add(PaperTopic(paper_id=paper.id, topic_id=topic.id))
        paper.status = PaperStatus.PUBLISHED
        self.db.commit()
